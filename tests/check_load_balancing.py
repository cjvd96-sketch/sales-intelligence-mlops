import os
import json
import time

import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:30080"
).rstrip("/")

TOTAL_REQUESTS = 100

TIMEOUT = 60

METRICS_PATH = ROOT / "reports" / "metrics"

FIGURES_PATH = ROOT / "reports" / "figures"

EVIDENCE_PATH = ROOT / "docs" / "evidencias"


# Recuperacion del esquema

response = requests.get(
    f"{API_URL}/schema",
    timeout=TIMEOUT
)

response.raise_for_status()

schema = response.json()


# Recuperacion del manifiesto

with open(
    ROOT / "model_manifest.json",
    encoding="utf-8"
) as archivo:

    manifest = json.load(archivo)


# Carga de registros reales

test_df = pd.read_parquet(
    ROOT / "data" / "processed" / "test.parquet"
)

muestra = test_df.sample(
    n=TOTAL_REQUESTS,
    random_state=42
).reset_index(drop=True)

registros = json.loads(
    muestra[schema["features"]].to_json(
        orient="records",
        double_precision=15
    )
)


# Ejecucion de solicitudes HTTP

resultados = []

print("PRUEBA DE BALANCEO DE CARGA")

print("Solicitudes programadas:", TOTAL_REQUESTS)

inicio_total = time.perf_counter()

for indice, registro in enumerate(registros):

    inicio = time.perf_counter()

    try:

        response = requests.post(
            f"{API_URL}/predict",
            json={"features": registro},
            headers={"Connection": "close"},
            timeout=TIMEOUT
        )

        latencia = (
            time.perf_counter() - inicio
        ) * 1000

        response.raise_for_status()

        resultado = response.json()

        assert resultado["status"] == "success"

        assert resultado["model_version"] == (
            manifest["model"]["version"]
        )

        assert resultado["run_id"] == (
            manifest["model"]["training_run_id"]
        )

        assert resultado["model_alias"] == (
            manifest["model"]["alias"]
        )

        prediccion = resultado[
            "prediction"
        ]["predicted_sales"]

        assert np.isfinite(prediccion)
        assert prediccion >= 0

        resultados.append({
            "request_id": indice + 1,
            "pod_name": resultado["pod_name"],
            "status_code": response.status_code,
            "model_version": resultado["model_version"],
            "store_nbr": registro["store_nbr"],
            "family": registro["family"],
            "actual_sales": float(
                muestra.loc[indice, "sales"]
            ),
            "predicted_sales": prediccion,
            "latency_ms": latencia,
            "inference_time_ms": (
                resultado["inference_time_ms"]
            ),
            "success": True
        })

        print(
            f"Solicitud {indice + 1:03d} | "
            f"Pod: {resultado['pod_name']} | "
            f"HTTP {response.status_code} | "
            f"{latencia:.2f} ms"
        )

    except Exception as error:

        resultados.append({
            "request_id": indice + 1,
            "success": False,
            "error": str(error)
        })

        print(
            f"Solicitud {indice + 1}: ERROR - {error}"
        )


tiempo_total = time.perf_counter() - inicio_total

df = pd.DataFrame(resultados)

exitosas = df[df["success"]].copy()

if exitosas.empty:

    df.to_csv(
        METRICS_PATH / "35_solicitudes_kubernetes.csv",
        index=False
    )

    raise RuntimeError(
        "Ninguna solicitud fue procesada correctamente."
    )


# Distribucion de solicitudes por pod

distribucion = (
    exitosas
    .groupby("pod_name")
    .agg(
        Solicitudes=("request_id", "count"),
        Latencia_Promedio_ms=("latency_ms", "mean"),
        Latencia_Maxima_ms=("latency_ms", "max"),
        Inferencia_Promedio_ms=(
            "inference_time_ms", "mean"
        )
    )
    .reset_index()
)

distribucion["Participacion_Pct"] = (
    distribucion["Solicitudes"]
    / len(exitosas)
    * 100
)

print("\nDISTRIBUCION DE SOLICITUDES")

print(distribucion.to_string(index=False))


# Indicadores generales

resumen = {
    "total_requests": TOTAL_REQUESTS,
    "successful_requests": len(exitosas),
    "failed_requests": TOTAL_REQUESTS - len(exitosas),
    "success_rate_pct": (
        len(exitosas) / TOTAL_REQUESTS * 100
    ),
    "unique_pods": exitosas["pod_name"].nunique(),
    "mean_latency_ms": float(
        exitosas["latency_ms"].mean()
    ),
    "median_latency_ms": float(
        exitosas["latency_ms"].median()
    ),
    "p95_latency_ms": float(
        exitosas["latency_ms"].quantile(0.95)
    ),
    "max_latency_ms": float(
        exitosas["latency_ms"].max()
    ),
    "total_time_seconds": tiempo_total,
    "requests_per_second": (
        len(exitosas) / tiempo_total
    )
}

print("\nRESUMEN GENERAL")

print(json.dumps(resumen, indent=4))


# Exportacion de resultados

df.to_csv(
    METRICS_PATH / "35_solicitudes_kubernetes.csv",
    index=False,
    encoding="utf-8-sig"
)

distribucion.to_csv(
    METRICS_PATH / "36_balanceo_carga_pods.csv",
    index=False,
    encoding="utf-8-sig"
)

with open(
    EVIDENCE_PATH / "kubernetes_load_balancing.json",
    "w",
    encoding="utf-8"
) as archivo:

    json.dump(
        resumen,
        archivo,
        indent=4,
        ensure_ascii=False
    )


# Grafica de balanceo de carga

fig, ax = plt.subplots(figsize=(12, 6))

nombres_pods = (
    distribucion["pod_name"]
    .str.split("-")
    .str[-1]
)

barras = ax.bar(
    nombres_pods,
    distribucion["Solicitudes"],
    color="#2563EB",
    width=0.55
)

ax.bar_label(
    barras,
    padding=5
)

ax.axhline(
    len(exitosas) / 3,
    color="#DC2626",
    linestyle="--",
    label="Distribucion uniforme teorica"
)

ax.set_title(
    "Balanceo de carga entre replicas de Kubernetes",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Identificador del pod")

ax.set_ylabel("Solicitudes procesadas")

ax.margins(y=0.20)

ax.legend()

plt.tight_layout()

plt.savefig(
    FIGURES_PATH / "16_balanceo_carga_kubernetes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# Grafica de latencia por pod

fig, ax = plt.subplots(figsize=(12, 6))

barras = ax.bar(
    nombres_pods,
    distribucion["Latencia_Promedio_ms"],
    color="#0D9488",
    width=0.55
)

ax.bar_label(
    barras,
    fmt="%.2f ms",
    padding=5
)

ax.set_title(
    "Latencia promedio de inferencia HTTP por pod",
    fontsize=15,
    fontweight="bold"
)

ax.set_xlabel("Identificador del pod")

ax.set_ylabel("Latencia promedio (ms)")

ax.margins(y=0.20)

plt.tight_layout()

plt.savefig(
    FIGURES_PATH / "17_latencia_pods_kubernetes.png",
    dpi=300,
    bbox_inches="tight"
)

plt.close(fig)


# Validaciones finales

assert resumen["successful_requests"] == TOTAL_REQUESTS, (
    "Existen solicitudes fallidas."
)

assert resumen["unique_pods"] == 3, (
    "No se verificaron las tres replicas esperadas."
)

print("\nBALANCEO DE CARGA: PASS")

print("CONSISTENCIA DE VERSION DEL MODELO: PASS")

print("DISPONIBILIDAD DE LAS TRES REPLICAS: PASS")

print("EXPORTACION DE EVIDENCIAS: PASS")