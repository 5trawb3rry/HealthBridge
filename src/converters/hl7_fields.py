from typing import Any


def field_repetitions(segment: dict[str, Any], field_number: int) -> list[Any]:
    fields = segment.get("fields")
    if not isinstance(fields, list):
        raise TypeError(f"{segment.get('segment', 'HL7')} fields must be a list")
    if len(fields) < field_number:
        return []

    repetitions = fields[field_number - 1]
    if not isinstance(repetitions, list):
        raise TypeError(
            f"{segment.get('segment', 'HL7')}-{field_number} "
            "must contain a list of repetitions"
        )
    return repetitions


def component_values(repetition: list[Any], component_index: int) -> list[str]:
    if component_index >= len(repetition):
        return []

    subcomponents = repetition[component_index]
    if not isinstance(subcomponents, list) or not all(
        isinstance(value, str) for value in subcomponents
    ):
        raise TypeError("HL7 components must contain lists of string subcomponents")

    return [value.strip() for value in subcomponents if value.strip()]
