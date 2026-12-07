import json

import mlflow
import mlflow.sklearn
import pandas as pd

from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

mlflow.set_tracking_uri(
    "http://127.0.0.1:5000"
)

mlflow.set_registry_uri(
    "http://127.0.0.1:5000"
)

manifest = json.loads(
    (ROOT / "model_manifest.json")
    .read_text(encoding="utf-8-sig")
)

version = str(
    manifest["model"]["version"]
)

modelo = mlflow.sklearn.load_model(
    f"models:/sales_forecast_model/{version}"
)

schema = json.loads(
    (ROOT / "feature_schema.json")
    .read_text(encoding="utf-8-sig")
)

features = schema["features"]

print("\nMODELO ANALIZADO")
print("Version:", version)
print("Tipo:", type(modelo).__name__)
print("Predictores:", len(features))


# IDENTIFICAR EL ESTIMADOR

estimador = modelo

if hasattr(modelo, "steps"):

    estimador = modelo.steps[-1][1]


# IMPORTANCIA DE VARIABLES

if not hasattr(
    estimador,
    "feature_importances_"
):

    raise ValueError(
        "No se encontraron importancias."
    )

importancias = estimador.feature_importances_

if hasattr(modelo, "steps") and len(modelo.steps) > 1:

    try:

        nombres = (
            modelo[:-1]
            .get_feature_names_out()
        )

    except (AttributeError, ValueError):

        raise ValueError(
            "No fue posible recuperar los nombres "
            "de los predictores transformados."
        )

else:

    nombres = features


if len(nombres) != len(importancias):

    raise ValueError(
        "La cantidad de variables no coincide "
        "con las importancias del modelo."
    )


tabla = pd.DataFrame({

    "Variable": nombres,

    "Importancia_Pct":
        importancias * 100

})

tabla = tabla.sort_values(

    "Importancia_Pct",

    ascending=False

).reset_index(drop=True)

tabla.insert(
    0,
    "Ranking",
    range(1, len(tabla) + 1)
)


print("\nTOP 15 VARIABLES MAS IMPORTANTES")

print(
    tabla.head(15)
    .to_string(index=False)
)


print("\nIMPORTANCIA DE ONPROMOTION")

promociones = tabla[
    tabla["Variable"].str.contains(
        "onpromotion",
        case=False,
        regex=False
    )
]

print(
    promociones.to_string(index=False)
)


# EXPORTAR EVIDENCIA

output = ROOT / "reports" / "metrics"

output.mkdir(
    parents=True,
    exist_ok=True
)

tabla.to_csv(

    output / "74_importancia_predictores.csv",

    index=False,

    encoding="utf-8-sig"
)

print("\nDIAGNOSTICO DE IMPORTANCIA: PASS")