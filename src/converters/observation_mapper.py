import math
import re
from decimal import Decimal, InvalidOperation
from typing import Any

from src.converters.hl7_fields import component_values, field_repetitions
from src.fhir.resources.observation import Observation


_OBSERVATION_STATUS_MAP = {
    "C": "corrected",
    "D": "entered-in-error",
    "F": "final",
    "I": "registered",
    "P": "preliminary",
    "R": "preliminary",
    "S": "preliminary",
    "U": "final",
}
_NUMERIC_PATTERN = re.compile(
    r"^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$"
)
_CODE_SYSTEM_URIS = {
    "LN": "http://loinc.org",
    "LOINC": "http://loinc.org",
    "SNM": "http://snomed.info/sct",
    "UCUM": "http://unitsofmeasure.org",
}


def _first_field_value(obx_segment: dict[str, Any], field_number: int) -> str | None:
    repetitions = field_repetitions(obx_segment, field_number)
    if not repetitions:
        return None

    repetition = repetitions[0]
    if not isinstance(repetition, list):
        raise TypeError(f"OBX-{field_number} repetitions must be lists of components")
    values = component_values(repetition, 0)
    return values[0] if values else None


def _map_numeric_value(value: str) -> int | float:
    if not _NUMERIC_PATTERN.fullmatch(value):
        raise ValueError(f"Invalid OBX-5 numeric value: {value!r}")

    try:
        decimal_value = Decimal(value)
    except InvalidOperation as error:
        raise ValueError(f"Invalid OBX-5 numeric value: {value!r}") from error

    if not decimal_value.is_finite():
        raise ValueError(f"Invalid OBX-5 numeric value: {value!r}")
    if "." not in value and "e" not in value.lower():
        return int(decimal_value)

    float_value = float(decimal_value)
    if not math.isfinite(float_value):
        raise ValueError(f"Invalid OBX-5 numeric value: {value!r}")
    return float_value


def _observation_code(obx_segment: dict[str, Any]) -> dict[str, Any]:
    repetitions = field_repetitions(obx_segment, 3)
    if not repetitions:
        raise ValueError("OBX-3 observation identifier is required")

    repetition = repetitions[0]
    if not isinstance(repetition, list):
        raise TypeError("OBX-3 repetitions must be lists of components")

    code_values = component_values(repetition, 0)
    display_values = component_values(repetition, 1)
    system_values = component_values(repetition, 2)
    code = code_values[0] if code_values else None
    display = display_values[0] if display_values else None
    if code is None and display is None:
        raise ValueError("OBX-3 observation identifier must contain a code or text")

    concept: dict[str, Any] = {}
    if code is not None:
        coding: dict[str, str] = {"code": code}
        if display is not None:
            coding["display"] = display
        if system_values:
            system = _coding_system_uri(system_values[0])
            if system is not None:
                coding["system"] = system
        concept["coding"] = [coding]
    if display is not None:
        concept["text"] = display
    return concept


def _coding_system_uri(system_code: str) -> str | None:
    if system_code in _CODE_SYSTEM_URIS:
        return _CODE_SYSTEM_URIS[system_code]
    if re.fullmatch(r"\d+(?:\.\d+)+", system_code):
        return f"urn:oid:{system_code}"
    return None


def _observation_unit(obx_segment: dict[str, Any]) -> dict[str, str]:
    repetitions = field_repetitions(obx_segment, 6)
    if not repetitions:
        return {}

    repetition = repetitions[0]
    if not isinstance(repetition, list):
        raise TypeError("OBX-6 repetitions must be lists of components")

    code_values = component_values(repetition, 0)
    display_values = component_values(repetition, 1)
    system_values = component_values(repetition, 2)
    if not code_values and not display_values:
        return {}

    unit: dict[str, str] = {
        "unit": display_values[0] if display_values else code_values[0]
    }
    if code_values and system_values:
        system = _coding_system_uri(system_values[0])
        if system is not None:
            unit["code"] = code_values[0]
            unit["system"] = system
    return unit


def _observation_value(
    obx_segment: dict[str, Any], value_type: str
) -> dict[str, Any]:
    value = _first_field_value(obx_segment, 5)
    if value is None:
        return {}

    if value_type == "NM":
        quantity: dict[str, Any] = {"value": _map_numeric_value(value)}
        quantity.update(_observation_unit(obx_segment))
        return {"valueQuantity": quantity}

    return {"valueString": value}


def map_obx_to_observation(obx_segment: dict[str, Any]) -> Observation:
    if not isinstance(obx_segment, dict):
        raise TypeError("OBX segment must be a dictionary")
    if obx_segment.get("segment") != "OBX":
        raise ValueError("Segment must be OBX")

    value_type = _first_field_value(obx_segment, 2)
    if value_type is None:
        raise ValueError("OBX-2 value type is required")
    value_type = value_type.upper()
    if value_type not in {"NM", "ST", "TX"}:
        raise ValueError(f"Unsupported OBX-2 value type: {value_type!r}")

    result_status = _first_field_value(obx_segment, 11)
    status = _OBSERVATION_STATUS_MAP.get(
        result_status.upper() if result_status is not None else "",
        "unknown",
    )

    observation_data: dict[str, Any] = {
        "resourceType": "Observation",
        "status": status,
        "code": _observation_code(obx_segment),
    }
    observation_data.update(_observation_value(obx_segment, value_type))

    return Observation.model_validate(observation_data)