import json
import subprocess

import requests

from pathlib import Path
from datetime import datetime, timezone


ROOT = Path(__file__).resolve().parents[1]

MANIFEST_PATH = ROOT / "model_manifest.json"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"

API_URL = "http://127.0.0.1:30080"

NAMESPACE = "sales-intelligence"

DEPLOYMENT = "sales-intelligence-api"


# Recuperacion del manifiesto original

with open(MANIFEST_PATH, encoding="utf-8") as archivo:

    manifest = json.load(archivo)


# Validacion del servicio desplegado

response = requests.get(
    f"{API_URL}/model-info",
    timeout=30
)

response.raise_for_status()

modelo = response.json()

assert modelo["version"] == manifest["model"]["version"]

assert modelo["alias"] == manifest["model"]["alias"]

assert modelo["run_id"] == (
    manifest["model"]["training_run_id"]
)


# Verificacion del Deployment

resultado = subprocess.run(
    [
        "kubectl",
        "--context", "docker-desktop",
        "get", "deployment", DEPLOYMENT,
        "-n", NAMESPACE,
        "-o", "json"
    ],
    capture_output=True,
    text=True,
    check=True
)

deployment = json.loads(resultado.stdout)

replicas = deployment["spec"]["replicas"]

disponibles = deployment["status"].get(
    "availableReplicas",
    0
)

assert replicas == 3

assert disponibles == 3


# Recuperacion de evidencias

def leer_evidencia(nombre):

    with open(
        EVIDENCE_PATH / nombre,
        encoding="utf-8-sig"
    ) as archivo:

        return json.load(archivo)


balanceo = leer_evidencia(
    "kubernetes_load_balancing.json"
)

autorreparacion = leer_evidencia(
    "kubernetes_self_healing.json"
)

escalamiento = leer_evidencia(
    "kubernetes_scaling.json"
)


# Validaciones

assert balanceo["unique_pods"] == 3

assert balanceo["success_rate_pct"] == 100

assert autorreparacion["recovered"] is True

assert len(escalamiento) == 2

assert [
    etapa["target_replicas"]
    for etapa in escalamiento
] == [5, 3]

assert all(
    etapa["completed"]
    for etapa in escalamiento
)


# Actualizacion del manifiesto

manifest["deployment"].update({

    "status": "deployed",

    "environment": "local_kubernetes",

    "namespace": NAMESPACE,

    "deployment_name": DEPLOYMENT,

    "service_name": "sales-intelligence-service",

    "docker_image": "sales-intelligence-api:1.0.0",

    "api_url": API_URL,

    "service_type": "NodePort",

    "node_port": 30080,

    "desired_replicas": replicas,

    "available_replicas": disponibles,

    "deployed_model_version": modelo["version"],

    "deployed_model_alias": modelo["alias"],

    "verified_at": datetime.now(
        timezone.utc
    ).isoformat(),

    "validation": {
        "load_balancing": balanceo,
        "self_healing": autorreparacion,
        "scaling": escalamiento
    }
})


# Exportacion

with open(
    MANIFEST_PATH,
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        manifest,
        archivo,
        indent=4,
        ensure_ascii=False,
        allow_nan=False
    )


print("MANIFIESTO ACTUALIZADO: PASS")

print("Estado:", manifest["deployment"]["status"])

print("Modelo:", modelo["model_name"])

print("Version:", modelo["version"])

print("Replicas disponibles:", disponibles)

print("Balanceo de carga: PASS")

print("Autorreparacion: PASS")

print("Escalamiento: PASS")