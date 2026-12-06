import os
import json
import time
import subprocess

import requests
import pandas as pd

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

NAMESPACE = "sales-intelligence"

DEPLOYMENT = "sales-intelligence-api"

SELECTOR = "app=sales-intelligence-api"

EXPECTED_REPLICAS = 3

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:30080"
).rstrip("/")

METRICS_PATH = ROOT / "reports" / "metrics"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"


# Funciones auxiliares de Kubernetes

def kubectl(*args):

    resultado = subprocess.run(
        ["kubectl", *args],
        capture_output=True,
        text=True,
        check=True,
        timeout=30
    )

    return resultado.stdout.strip()


def obtener_pods():

    respuesta = kubectl(
        "get", "pods",
        "-n", NAMESPACE,
        "-l", SELECTOR,
        "-o", "json"
    )

    return json.loads(respuesta)["items"]


def pod_disponible(pod):

    if pod["metadata"].get("deletionTimestamp"):
        return False

    condiciones = pod["status"].get(
        "conditions", []
    )

    return any(
        condicion["type"] == "Ready"
        and condicion["status"] == "True"
        for condicion in condiciones
    )


# Verificacion del contexto de Kubernetes

contexto = kubectl(
    "config", "current-context"
)

assert contexto == "docker-desktop", (
    "Contexto de Kubernetes no autorizado "
    "para esta prueba."
)


# Verificacion del estado inicial

pods_iniciales = obtener_pods()

nombres_iniciales = {
    pod["metadata"]["name"]
    for pod in pods_iniciales
}

assert len(pods_iniciales) == EXPECTED_REPLICAS

assert all(
    pod_disponible(pod)
    for pod in pods_iniciales
)

print("ESTADO INICIAL")

for nombre in sorted(nombres_iniciales):
    print(nombre)


# Recuperacion del esquema del modelo

response = requests.get(
    f"{API_URL}/schema",
    timeout=30
)

response.raise_for_status()

schema = response.json()


# Carga de un registro real de prueba

test_df = pd.read_parquet(
    ROOT / "data" / "processed" / "test.parquet"
)

registro = json.loads(
    test_df.head(1)[schema["features"]].to_json(
        orient="records",
        double_precision=15
    )
)[0]


# Prediccion de referencia

response = requests.post(
    f"{API_URL}/predict",
    json={"features": registro},
    timeout=30
)

response.raise_for_status()

referencia = response.json()

venta_referencia = referencia[
    "prediction"
]["predicted_sales"]

version_referencia = referencia["model_version"]

run_referencia = referencia["run_id"]


# Seleccion del pod que sera eliminado

pod_eliminado = sorted(
    nombres_iniciales
)[0]

print("\nPOD SELECCIONADO PARA ELIMINACION")

print(pod_eliminado)


# Inicio de la prueba

inicio = time.perf_counter()

print(
    kubectl(
        "delete", "pod",
        pod_eliminado,
        "-n", NAMESPACE,
        "--wait=false"
    )
)

resultados = []

recuperado = False

pod_nuevo = None

tiempo_recuperacion = None


# Monitoreo durante la recuperacion

while time.perf_counter() - inicio < 360:

    tiempo_actual = time.perf_counter() - inicio

    fila = {
        "elapsed_seconds": round(tiempo_actual, 4),
        "success": False
    }

    # Verificacion de continuidad del servicio

    try:

        inicio_http = time.perf_counter()

        response = requests.post(
            f"{API_URL}/predict",
            json={"features": registro},
            headers={"Connection": "close"},
            timeout=10
        )

        fila["latency_ms"] = (
            time.perf_counter() - inicio_http
        ) * 1000

        fila["status_code"] = response.status_code

        response.raise_for_status()

        resultado = response.json()

        venta = resultado[
            "prediction"
        ]["predicted_sales"]

        assert resultado["model_version"] == (
            version_referencia
        )

        assert resultado["run_id"] == (
            run_referencia
        )

        assert abs(
            venta - venta_referencia
        ) <= max(
            1e-6,
            abs(venta_referencia) * 1e-6
        )

        fila["pod_name"] = resultado["pod_name"]

        fila["predicted_sales"] = venta

        fila["success"] = True

    except Exception as error:

        fila["error"] = str(error)


    # Verificacion del estado de las replicas

    pods_actuales = obtener_pods()

    pods_ready = {
        pod["metadata"]["name"]
        for pod in pods_actuales
        if pod_disponible(pod)
    }

    nuevos_pods = (
        pods_ready - nombres_iniciales
    )

    fila["ready_pods"] = len(pods_ready)

    resultados.append(fila)

    print(
        f"Tiempo: {tiempo_actual:.2f} s | "
        f"Pods Ready: {len(pods_ready)} | "
        f"Solicitud exitosa: {fila['success']}"
    )

    # Validacion de recuperacion

    if (
        len(pods_ready) == EXPECTED_REPLICAS
        and nuevos_pods
        and pod_eliminado not in pods_ready
    ):

        recuperado = True

        pod_nuevo = sorted(nuevos_pods)[0]

        tiempo_recuperacion = (
            time.perf_counter() - inicio
        )

        break

    time.sleep(1)


# Consolidacion de resultados

df = pd.DataFrame(resultados)

solicitudes_exitosas = int(
    df["success"].sum()
)

solicitudes_fallidas = (
    len(df) - solicitudes_exitosas
)

resumen = {
    "deployment": DEPLOYMENT,
    "expected_replicas": EXPECTED_REPLICAS,
    "initial_pods": sorted(nombres_iniciales),
    "deleted_pod": pod_eliminado,
    "replacement_pod": pod_nuevo,
    "recovered": recuperado,
    "recovery_seconds": tiempo_recuperacion,
    "total_requests": len(df),
    "successful_requests": solicitudes_exitosas,
    "failed_requests": solicitudes_fallidas,
    "success_rate_pct": (
        solicitudes_exitosas / len(df) * 100
    ),
    "model_version": version_referencia
}


# Exportacion automatica de resultados

df.to_csv(
    METRICS_PATH / "38_prueba_autorreparacion.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    EVIDENCE_PATH / "kubernetes_self_healing.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        resumen,
        archivo,
        indent=4,
        ensure_ascii=False
    )


# Exportacion del estado final

estado_final = kubectl(
    "get", "pods",
    "-n", NAMESPACE,
    "-o", "wide"
)

with open(
    EVIDENCE_PATH / "kubernetes_self_healing_pods.txt",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(estado_final)


# Resultados finales

print("\nRESUMEN DE AUTORREPARACION")

print(json.dumps(resumen, indent=4))

print("\nESTADO FINAL DE LOS PODS")

print(estado_final)

assert recuperado, (
    "No se recuperaron las tres replicas."
)

print("\nAUTORREPARACION: PASS")

if solicitudes_fallidas == 0:

    print("CONTINUIDAD DEL SERVICIO: PASS")

else:

    print(
        "CONTINUIDAD DEL SERVICIO: "
        "Se detectaron solicitudes fallidas."
    )

print("EXPORTACION DE EVIDENCIAS: PASS")