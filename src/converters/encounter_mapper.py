import re
from datetime import datetime
from typing import Any

from src.converters.hl7_fields import component_values, field_repetitions
from src.fhir.models.encounter import Encounter
from src.fhir.resources.common import Coding


_PATIENT_CLASS_CODINGS = {
    "I": ("IMP", "inpatient encounter"),
    "O": ("AMB", "ambulatory"),
    "E": ("EMER", "emergency"),
}
_HL7_TIMESTAMP_PATTERN = re.compile(
    r"^(?P<date>\d{4}(?:\d{2}(?:\d{2})?)?)"
    r"(?P<time>\d{2}(?:\d{2}(?:\d{2}(?:\.\d{1,4})?)?)?)?"
    r"(?P<offset>[+-]\d{4})?$"
)
_TIMEZONE_PATTERN = re.compile(r"^(?P<sign>[+-])(?P<hours>\d{2}):?(?P<minutes>\d{2})$")
_V3_ACT_CODE_SYSTEM = "http://terminology.hl7.org/CodeSystem/v3-ActCode"


def _normalize_timezone(value: str) -> str:
    if value == "Z":
        return value

    match = _TIMEZONE_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError(
            "default_timezone must be 'Z' or a timezone offset such as '+05:00'"
        )

    hours = int(match.group("hours"))
    minutes = int(match.group("minutes"))
    if hours > 14 or minutes > 59 or (hours == 14 and minutes != 0):
        raise ValueError(f"Invalid FHIR timezone offset: {value!r}")

    return f"{match.group('sign')}{hours:02d}:{minutes:02d}"


def _format_hl7_timestamp(value: str, default_timezone: str | None) -> str:
    match = _HL7_TIMESTAMP_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid HL7 timestamp: {value!r}")

    date_value = match.group("date")
    date_format = {4: "%Y", 6: "%Y%m", 8: "%Y%m%d"}.get(len(date_value))
    if date_format is None:
        raise ValueError(f"Invalid HL7 timestamp: {value!r}")

    try:
        parsed_date = datetime.strptime(date_value, date_format)
    except ValueError as error:
        raise ValueError(f"Invalid HL7 timestamp: {value!r}") from error

    if len(date_value) == 4:
        formatted_date = parsed_date.strftime("%Y")
    elif len(date_value) == 6:
        formatted_date = parsed_date.strftime("%Y-%m")
    else:
        formatted_date = parsed_date.strftime("%Y-%m-%d")

    time_value = match.group("time")
    offset = match.group("offset")
    if time_value is None:
        if offset is not None:
            raise ValueError("An HL7 timezone offset requires a time component")
        return formatted_date

    time_parts, separator, fraction = time_value.partition(".")
    hour = int(time_parts[:2])
    minute = int(time_parts[2:4]) if len(time_parts) >= 4 else 0
    second = int(time_parts[4:6]) if len(time_parts) >= 6 else 0
    if hour > 23 or minute > 59 or second > 60:
        raise ValueError(f"Invalid HL7 timestamp: {value!r}")

    timezone = _normalize_timezone(offset) if offset is not None else default_timezone
    if timezone is None:
        raise ValueError(
            "HL7 timestamp has a time but no timezone; provide default_timezone"
        )

    formatted_time = f"{hour:02d}:{minute:02d}:{second:02d}"
    if separator:
        formatted_time += f".{fraction}"
    return f"{formatted_date}T{formatted_time}{timezone}"


def map_pv1_to_encounter(
    pv1_segment: dict[str, Any],
    default_timezone: str | None = None,
) -> Encounter:
    """Map PV1-2, PV1-44, and PV1-45 without inferring encounter status."""
    if not isinstance(pv1_segment, dict):
        raise TypeError("PV1 segment must be a dictionary")
    if pv1_segment.get("segment") != "PV1":
        raise ValueError("Segment must be PV1")

    normalized_default_timezone = (
        _normalize_timezone(default_timezone) if default_timezone is not None else None
    )

    patient_class_repetitions = field_repetitions(pv1_segment, 2)
    if not patient_class_repetitions:
        raise ValueError("PV1-2 patient class is required")
    patient_class_repetition = patient_class_repetitions[0]
    if not isinstance(patient_class_repetition, list):
        raise TypeError("PV1-2 repetitions must be lists of components")
    patient_class_values = component_values(patient_class_repetition, 0)
    if not patient_class_values:
        raise ValueError("PV1-2 patient class is required")

    patient_class = patient_class_values[0].upper()
    coding = _PATIENT_CLASS_CODINGS.get(patient_class)
    if coding is None:
        raise ValueError(f"Unsupported PV1-2 patient class: {patient_class!r}")

    encounter_data: dict[str, Any] = {
        "resourceType": "Encounter",
        "status": "unknown",
        "class": Coding(
            system=_V3_ACT_CODE_SYSTEM,
            code=coding[0],
            display=coding[1],
        ).model_dump(exclude_none=True),
    }

    period: dict[str, str] = {}
    for field_number, period_key in ((44, "start"), (45, "end")):
        repetitions = field_repetitions(pv1_segment, field_number)
        if not repetitions:
            continue
        repetition = repetitions[0]
        if not isinstance(repetition, list):
            raise TypeError(f"PV1-{field_number} repetitions must be lists of components")
        timestamp_values = component_values(repetition, 0)
        if timestamp_values:
            period[period_key] = _format_hl7_timestamp(
                timestamp_values[0], normalized_default_timezone
            )

    if period:
        encounter_data["period"] = period

    return Encounter.model_validate(encounter_data)