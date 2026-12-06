import ast
import json

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

NOTEBOOK_PATH = (
    ROOT / "notebooks" / "04_monitoreo_drift.ipynb"
)

OUTPUT_PATH = (
    ROOT / "monitoring" / "monitoring_functions.py"
)


# Funciones que se reutilizaran

FUNCIONES_REQUERIDAS = [

    "clasificar_psi",

    "calcular_psi",

    "calcular_psi_categorico",

    "calcular_psi_numerico",

    "calcular_ks",

    "calcular_wasserstein",

    "calcular_chi2",

    "nuevas_categorias",

    "evaluar_data_drift",

    "clasificar_variable_comercial",

    "interpretar_drift",

    "calcular_metricas_monitoreo",

    "clasificar_degradacion",

    "clasificar_desviacion_comercial",

    "evaluar_segmentos",

    "decidir_reentrenamiento"
]


# Lectura del notebook

with open(
    NOTEBOOK_PATH,
    encoding="utf-8"
) as archivo:

    notebook = json.load(archivo)


# Recuperacion de las funciones

funciones = {}

for celda in notebook["cells"]:

    if celda["cell_type"] != "code":
        continue

    codigo = celda["source"]

    if isinstance(codigo, list):
        codigo = "".join(codigo)

    try:

        arbol = ast.parse(codigo)

    except SyntaxError:

        continue

    for nodo in arbol.body:

        if isinstance(nodo, ast.FunctionDef):

            if nodo.name in FUNCIONES_REQUERIDAS:

                funciones[nodo.name] = (
                    ast.get_source_segment(
                        codigo,
                        nodo
                    )
                )


# Validacion de funciones requeridas

faltantes = (
    set(FUNCIONES_REQUERIDAS)
    - set(funciones)
)

assert not faltantes, (
    f"Funciones no encontradas: {faltantes}"
)


# Encabezado del modulo reutilizable

encabezado = '''
import json

import numpy as np
import pandas as pd

from pathlib import Path

from scipy.stats import (
    ks_2samp,
    chi2_contingency,
    wasserstein_distance
)

from sklearn.metrics import (
    mean_absolute_error,
    mean_squared_error,
    r2_score
)


ROOT = Path(__file__).resolve().parents[1]


# Configuracion de caracteristicas

with open(
    ROOT / "feature_schema.json",
    encoding="utf-8"
) as archivo:

    schema = json.load(archivo)


# Politica de monitoreo

with open(
    ROOT / "monitoring" / "monitoring_policy.json",
    encoding="utf-8"
) as archivo:

    politica = json.load(archivo)


FEATURES = schema["features"]

TARGET = schema["target"]

VARIABLES_BINARIAS = list(
    schema["binary_features"]
)

VARIABLES_CATEGORICAS = [
    variable
    for variable in schema["categorical_features"]
    if variable not in VARIABLES_BINARIAS
]

VARIABLES_NUMERICAS = [
    variable
    for variable in FEATURES
    if variable not in VARIABLES_BINARIAS
    and variable not in VARIABLES_CATEGORICAS
]


# Umbrales de Data Drift

PSI_WARNING = politica["data_drift"]["warning"]

PSI_CRITICAL = politica["data_drift"]["critical"]

PSI_BINS = politica["data_drift"]["bins"]

PSI_EPSILON = 1e-6

STATISTICAL_ALPHA = 0.05

NULL_WARNING_PP = (
    politica["data_drift"]["null_warning_pp"]
)

NULL_CRITICAL_PP = (
    politica["data_drift"]["null_critical_pp"]
)


# Umbrales de desempeno predictivo

CONCEPT_WARNING = (
    politica["performance"]["warning_relative_pct"]
)

CONCEPT_CRITICAL = (
    politica["performance"]["critical_relative_pct"]
)

DIAS_CRITICOS_CONSECUTIVOS = (
    politica["performance"]["consecutive_critical_days"]
)


# Umbrales comerciales

COMMERCIAL_WARNING = (
    politica["commercial"]["warning_deviation_pct"]
)

COMMERCIAL_CRITICAL = (
    politica["commercial"]["critical_deviation_pct"]
)

'''


# Consolidacion del modulo

contenido = encabezado.strip() + "\n\n"

for nombre in FUNCIONES_REQUERIDAS:

    contenido += funciones[nombre]

    contenido += "\n\n\n"


# Validacion de sintaxis

compile(
    contenido,
    str(OUTPUT_PATH),
    "exec"
)


# Exportacion

OUTPUT_PATH.write_text(
    contenido,
    encoding="utf-8"
)


print("Funciones encontradas:", len(funciones))

print(
    "Funciones exportadas:",
    len(FUNCIONES_REQUERIDAS)
)

print("Archivo generado:", OUTPUT_PATH.name)

print("\nEXPORTACION DE FUNCIONES: PASS")