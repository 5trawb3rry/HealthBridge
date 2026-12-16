import re
from datetime import datetime
from typing import Any

from src.converters.hl7_fields import component_values, field_repetitions
from src.fhir.models.patient import Patient


_ADMINISTRATIVE_SEX_TO_GENDER = {
    "A": "other",
    "F": "female",
    "M": "male",
    "N": "unknown",
    "O": "other",
    "U": "unknown",
    "X": "other",
}
_HL7_DATE_TIME_PATTERN = re.compile(
    r"^(?P<date>\d{4}(?:\d{2}(?:\d{2})?)?)"
    r"(?:\d{2}(?:\d{2}(?:\d{2}(?:\.\d{1,4})?)?)?)?"
    r"(?:[+-]\d{4})?$"
)


def _format_birth_date(value: str) -> str:
    match = _HL7_DATE_TIME_PATTERN.fullmatch(value)
    if match is None:
        raise ValueError(f"Invalid HL7 PID-7 date/time: {value!r}")

    date_value = match.group("date")
    date_format = {4: "%Y", 6: "%Y%m", 8: "%Y%m%d"}.get(len(date_value))
    if date_format is None:
        raise ValueError(f"Invalid HL7 PID-7 date/time: {value!r}")

    try:
        parsed_date = datetime.strptime(date_value, date_format)
    except ValueError as error:
        raise ValueError(f"Invalid HL7 PID-7 date/time: {value!r}") from error

    if len(date_value) == 4:
        return parsed_date.strftime("%Y")
    if len(date_value) == 6:
        return parsed_date.strftime("%Y-%m")
    return parsed_date.strftime("%Y-%m-%d")


def map_pid_to_patient(pid_segment: dict[str, Any]) -> Patient:
    if not isinstance(pid_segment, dict):
        raise TypeError("PID segment must be a dictionary")
    if pid_segment.get("segment") != "PID":
        raise ValueError("Segment must be PID")

    patient_data: dict[str, Any] = {"resourceType": "Patient"}

    identifiers = []
    for repetition in field_repetitions(pid_segment, 3):
        if not isinstance(repetition, list):
            raise TypeError("PID-3 repetitions must be lists of components")
        identifier_values = component_values(repetition, 0)
        if identifier_values:
            identifiers.append({"value": identifier_values[0]})
    if identifiers:
        patient_data["identifier"] = identifiers

    names = []
    for repetition in field_repetitions(pid_segment, 5):
        if not isinstance(repetition, list):
            raise TypeError("PID-5 repetitions must be lists of components")
        family_values = component_values(repetition, 0)
        given_values = component_values(repetition, 1)
        given_values.extend(component_values(repetition, 2))
        name = {}
        if family_values:
            name["family"] = " ".join(family_values)
        if given_values:
            name["given"] = given_values
        if name:
            names.append(name)
    if names:
        patient_data["name"] = names

    birth_date_repetitions = field_repetitions(pid_segment, 7)
    if birth_date_repetitions:
        birth_date_repetition = birth_date_repetitions[0]
        if not isinstance(birth_date_repetition, list):
            raise TypeError("PID-7 repetitions must be lists of components")
        birth_date_values = component_values(birth_date_repetition, 0)
        if birth_date_values:
            patient_data["birthDate"] = _format_birth_date(birth_date_values[0])

    sex_repetitions = field_repetitions(pid_segment, 8)
    if sex_repetitions:
        sex_repetition = sex_repetitions[0]
        if not isinstance(sex_repetition, list):
            raise TypeError("PID-8 repetitions must be lists of components")
        sex_values = component_values(sex_repetition, 0)
        if sex_values:
            sex_code = sex_values[0].upper()
            gender = _ADMINISTRATIVE_SEX_TO_GENDER.get(sex_code)
            if gender is None:
                raise ValueError(
                    f"Unsupported HL7 PID-8 administrative sex code: {sex_code!r}"
                )
            patient_data["gender"] = gender

    return Patient.model_validate(patient_data)