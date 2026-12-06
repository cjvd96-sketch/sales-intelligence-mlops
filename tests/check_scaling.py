import os
import json
import time
import math
import subprocess

import requests
import pandas as pd
import matplotlib.pyplot as plt

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

NAMESPACE = "sales-intelligence"

DEPLOYMENT = "sales-intelligence-api"

SELECTOR = "app=sales-intelligence-api"

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:30080"
).rstrip("/")

METRICS_PATH = ROOT / "reports" / "metrics"

FIGURES_PATH = ROOT / "reports" / "figures"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"


# Funciones de Kubernetes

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


def obtener_pods_ready():

    pods = obtener_pods()

    disponibles = []

    for pod in pods:

        if pod["metadata"].get(
            "deletionTimestamp"
        ):
            continue

        condiciones = pod["status"].get(
            "conditions", []
        )

        if any(
            c["type"] == "Ready"
            and c["status"] == "True"
            for c in condiciones
        ):

            disponibles.append(
                pod["metadata"]["name"]
            )

    return disponibles


# Validacion del contexto

assert kubectl(
    "config", "current-context"
) == "docker-desktop"


# Validacion del estado inicial

assert len(obtener_pods()) == 3

assert len(obtener_pods_ready()) == 3


# Recuperacion del esquema

response = requests.get(
    f"{API_URL}/schema",
    timeout=30
)

response.raise_for_status()

schema = response.json()


# Carga de registros reales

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

version_referencia = referencia["model_version"]

run_referencia = referencia["run_id"]

venta_referencia = referencia[
    "prediction"
]["predicted_sales"]


# Registro de resultados

resultados = []

resumen_etapas = []

inicio_prueba = time.perf_counter()


# Funcion de escalamiento

def ejecutar_escalamiento(
    etapa,
    replicas_objetivo
):

    replicas_iniciales = len(
        obtener_pods_ready()
    )

    print(f"\nETAPA: {etapa}")

    print(
        f"Escalamiento: {replicas_iniciales} "
        f"-> {replicas_objetivo}"
    )

    inicio = time.perf_counter()

    print(
        kubectl(
            "scale",
            f"deployment/{DEPLOYMENT}",
            f"--replicas={replicas_objetivo}",
            "-n", NAMESPACE
        )
    )

    registros_etapa = []

    completado = False

    tiempo_escalamiento = None

    while time.perf_counter() - inicio < 360:

        fila = {
            "stage": etapa,
            "target_replicas": replicas_objetivo,
            "elapsed_seconds": round(
                time.perf_counter() - inicio_prueba,
                4
            ),
            "success": False
        }

        # Verificacion del servicio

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

            fila["status_code"] = (
                response.status_code
            )

            response.raise_for_status()

            resultado = response.json()

            assert resultado["model_version"] == (
                version_referencia
            )

            assert resultado["run_id"] == (
                run_referencia
            )

            venta = resultado[
                "prediction"
            ]["predicted_sales"]

            assert math.isclose(
                venta,
                venta_referencia,
                rel_tol=1e-6,
                abs_tol=1e-6
            )

            fila["pod_name"] = (
                resultado["pod_name"]
            )

            fila["predicted_sales"] = venta

            fila["success"] = True

        except Exception as error:

            fila["error"] = str(error)

        # Estado de las replicas

        pods_ready = obtener_pods_ready()

        total_pods = len(obtener_pods())

        fila["ready_pods"] = len(pods_ready)

        fila["total_pods"] = total_pods

        resultados.append(fila)

        registros_etapa.append(fila)

        print(
            f"Tiempo: "
            f"{time.perf_counter() - inicio:.2f} s | "
            f"Ready: {len(pods_ready)} | "
            f"Objetivo: {replicas_objetivo} | "
            f"Solicitud: {fila['success']}"
        )

        # Validacion del objetivo

        if (
            len(pods_ready) == replicas_objetivo
            and total_pods == replicas_objetivo
        ):

            completado = True

            tiempo_escalamiento = (
                time.perf_counter() - inicio
            )

            break

        time.sleep(1)

    exitosas = sum(
        fila["success"]
        for fila in registros_etapa
    )

    total = len(registros_etapa)

    resumen = {
        "stage": etapa,
        "initial_replicas": replicas_iniciales,
        "target_replicas": replicas_objetivo,
        "completed": completado,
        "scaling_seconds": tiempo_escalamiento,
        "total_requests": total,
        "successful_requests": exitosas,
        "failed_requests": total - exitosas,
        "success_rate_pct": (
            exitosas / total * 100
            if total else 0
        )
    }

    resumen_etapas.append(resumen)

    # Evidencia del estado alcanzado

    estado = kubectl(
        "get",
        "deployments,pods,services",
        "-n", NAMESPACE,
        "-o", "wide"
    )

    with open(
        EVIDENCE_PATH /
        f"kubernetes_{etapa.lower()}.txt",
        "w",
        encoding="utf-8"
    ) as archivo:

        archivo.write(estado)

    print(json.dumps(resumen, indent=4))

    assert completado, (
        f"No se completo la etapa {etapa}"
    )


# Ejecucion de las pruebas

try:

    ejecutar_escalamiento(
        "Scale_Up",
        5
    )

    print("\nESCALAMIENTO A 5 REPLICAS: PASS")

    # Mantener las cinco replicas durante la prueba

    time.sleep(10)

    ejecutar_escalamiento(
        "Scale_Down",
        3
    )

    print("\nREDUCCION A 3 REPLICAS: PASS")

finally:

    # Restablecer la configuracion original

    kubectl(
        "scale",
        f"deployment/{DEPLOYMENT}",
        "--replicas=3",
        "-n", NAMESPACE
    )

    # Exportar los resultados disponibles

    pd.DataFrame(resultados).to_csv(
        METRICS_PATH /
        "39_prueba_escalamiento.csv",
        index=False,
        encoding="utf-8-sig"
    )

    pd.DataFrame(resumen_etapas).to_csv(
        METRICS_PATH /
        "40_resumen_escalamiento.csv",
        index=False,
        encoding="utf-8-sig"
    )

    with open(
        EVIDENCE_PATH /
        "kubernetes_scaling.json",
        "w",
        encoding="utf-8"
    ) as archivo:

        json.dump(
            resumen_etapas,
            archivo,
            indent=4,
            ensure_ascii=False
        )


# Consolidacion de resultados

df = pd.DataFrame(resultados)

resumen_df = pd.DataFrame(resumen_etapas)


# Grafica de evolucion de replicas

fig, ax = plt.subplots(figsize=(13, 6))

ax.step(
    df["elapsed_seconds"],
    df["ready_pods"],
    where="post",
    color="#2563EB",
    linewidth=2.5,
    label="Replicas disponibles"
)

ax.step(
    df["elapsed_seconds"],
    df["target_replicas"],
    where="post",
    color="#16A34A",
    linestyle="--",
    linewidth=2,
    label="Replicas objetivo"
)

ax.set_title(
    "Escalamiento horizontal en Kubernetes",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Tiempo transcurrido (segundos)")

ax.set_ylabel("Cantidad de replicas")

ax.set_yticks(range(0, 7))

ax.grid(alpha=0.3)

ax.legend()

plt.tight_layout()

plt.savefig(
    FIGURES_PATH /
    "18_escalamiento_kubernetes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# Grafica de tiempos de escalamiento

fig, ax = plt.subplots(figsize=(10, 5))

barras = ax.bar(
    resumen_df["stage"],
    resumen_df["scaling_seconds"],
    color=["#2563EB", "#0D9488"],
    width=0.5
)

ax.bar_label(
    barras,
    fmt="%.2f s",
    padding=5
)

ax.set_title(
    "Tiempo de escalamiento por etapa",
    fontsize=15,
    fontweight="bold"
)

ax.set_ylabel("Tiempo (segundos)")

ax.margins(y=0.20)

plt.tight_layout()

plt.savefig(
    FIGURES_PATH /
    "19_tiempos_escalamiento.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# Resultados finales

print("\nRESUMEN DE ESCALAMIENTO")

print(resumen_df.to_string(index=False))

assert len(obtener_pods_ready()) == 3

assert len(obtener_pods()) == 3

print("\nESCALAMIENTO HORIZONTAL: PASS")

if df["success"].all():

    print("CONTINUIDAD DEL SERVICIO: PASS")

else:

    print(
        "CONTINUIDAD DEL SERVICIO: "
        "Se detectaron solicitudes fallidas."
    )

print("CONFIGURACION ORIGINAL RESTABLECIDA: PASS")

print("EXPORTACION DE EVIDENCIAS: PASS")