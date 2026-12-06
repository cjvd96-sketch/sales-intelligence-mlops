import math

import pandas as pd

from pydantic import BaseModel, ConfigDict, Field
from typing import Any


class PredictionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    features: dict[str, Any]


class BatchPredictionRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    records: list[dict[str, Any]] = Field(
        min_length=1,
        max_length=1000
    )


def validar_registro(registro, schema):

    features = schema["features"]
    numericas = schema["numerical_features"]
    binarias = schema["binary_features"]
    categoricas = schema["categorical_features"]
    tipos = schema["feature_dtypes"]

    # Validacion de campos obligatorios

    faltantes = set(features) - set(registro)

    if faltantes:
        raise ValueError(
            f"Variables faltantes: {sorted(faltantes)}"
        )

    # Validacion de campos adicionales

    adicionales = set(registro) - set(features)

    if adicionales:
        raise ValueError(
            f"Variables no autorizadas: {sorted(adicionales)}"
        )

    # Validacion de variables predictoras

    for variable in features:

        valor = registro[variable]

        tipo = tipos[variable].lower()

        es_entero = tipo.startswith(
            ("int", "uint")
        )

        if valor is None:

            if (
                variable in binarias
                or variable in ["store_nbr", "family"]
                or es_entero
            ):
                raise ValueError(
                    f"{variable} no admite valores nulos."
                )

            continue

        if variable in binarias:

            if valor not in (0, 1):
                raise ValueError(
                    f"{variable} debe contener 0 o 1."
                )

        if (
            variable in numericas
            or es_entero
            or tipo.startswith("float")
        ):

            if (
                isinstance(valor, bool)
                or not isinstance(valor, (int, float))
            ):
                raise ValueError(
                    f"{variable} debe ser numerica."
                )

            if not math.isfinite(valor):
                raise ValueError(
                    f"{variable} contiene un valor no finito."
                )

            if es_entero and valor != int(valor):
                raise ValueError(
                    f"{variable} debe ser un numero entero."
                )

        elif variable in categoricas:

            if not isinstance(valor, str):
                raise ValueError(
                    f"{variable} debe ser una cadena de texto."
                )

    # Validacion del alcance comercial

    if registro["store_nbr"] not in schema["selected_stores"]:

        raise ValueError(
            "Sucursal fuera del alcance del modelo."
        )

    if registro["family"] not in schema["selected_families"]:

        raise ValueError(
            "Familia fuera del alcance del modelo."
        )

    if registro["onpromotion"] is None:

        raise ValueError(
            "La cantidad de promociones es obligatoria."
        )

    if registro["onpromotion"] < 0:

        raise ValueError(
            "La cantidad de promociones no puede ser negativa."
        )

    return {
        variable: registro[variable]
        for variable in features
    }


def preparar_dataframe(registros, schema):

    registros_validados = []

    for indice, registro in enumerate(registros):

        try:

            registros_validados.append(
                validar_registro(registro, schema)
            )

        except ValueError as error:

            raise ValueError(
                f"Registro {indice + 1}: {error}"
            ) from error

    dataframe = pd.DataFrame(
        registros_validados,
        columns=schema["features"]
    )

    # Recuperacion de los tipos originales

    for variable, tipo in schema["feature_dtypes"].items():

        dataframe[variable] = (
            dataframe[variable].astype(tipo)
        )

    return dataframe