import pytest

from src.converters.encounter_mapper import map_pv1_to_encounter
from src.fhir.models.encounter import Encounter
from src.hl7.parser import parse_message


def parse_pv1(patient_class, admit_time="", discharge_time=""):
    fields = [""] * 45
    fields[0] = "1"
    fields[1] = patient_class
    fields[43] = admit_time
    fields[44] = discharge_time
    message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ADT^A01|12345|P|2.5\n"
        "PV1|" + "|".join(fields)
    )
    return parse_message(message)["segments"][1]


@pytest.mark.parametrize(
    ("patient_class", "expected_code", "expected_display"),
    [
        ("I", "IMP", "inpatient encounter"),
        ("O", "AMB", "ambulatory"),
        ("E", "EMER", "emergency"),
    ],
)
def test_map_pv1_to_encounter_maps_class_codes(
    patient_class, expected_code, expected_display
):
    encounter = map_pv1_to_encounter(parse_pv1(patient_class))

    assert isinstance(encounter, Encounter)
    assert encounter.class_.system == (
        "http://terminology.hl7.org/CodeSystem/v3-ActCode"
    )
    assert encounter.class_.code == expected_code
    assert encounter.class_.display == expected_display
    assert encounter.status == "unknown"
    assert encounter.period is None


def test_map_pv1_to_encounter_converts_timestamps_and_keeps_unknown_status():
    encounter = map_pv1_to_encounter(
        parse_pv1("I", "20261215103000+0500", "20261215114500-0400")
    )

    assert encounter.period is not None
    assert encounter.period.start == "2026-12-15T10:30:00+05:00"
    assert encounter.period.end == "2026-12-15T11:45:00-04:00"
    assert encounter.status == "unknown"


def test_map_pv1_to_encounter_uses_explicit_default_timezone():
    encounter = map_pv1_to_encounter(
        parse_pv1("O", "20261215103000", ""),
        default_timezone="+05:00",
    )

    assert encounter.period is not None
    assert encounter.period.start == "2026-12-15T10:30:00+05:00"
    assert encounter.period.end is None


def test_map_pv1_to_encounter_accepts_date_only_timestamps_without_timezone():
    encounter = map_pv1_to_encounter(parse_pv1("E", "20261215", ""))

    assert encounter.period is not None
    assert encounter.period.start == "2026-12-15"


def test_map_pv1_to_encounter_requires_timezone_for_timed_values():
    with pytest.raises(ValueError, match="provide default_timezone"):
        map_pv1_to_encounter(parse_pv1("I", "20261215103000"))


def test_map_pv1_to_encounter_rejects_invalid_timestamp_and_timezone():
    with pytest.raises(ValueError, match="Invalid HL7 timestamp"):
        map_pv1_to_encounter(parse_pv1("I", "20260230103000+0500"))

    with pytest.raises(ValueError, match="Invalid FHIR timezone offset"):
        map_pv1_to_encounter(
            parse_pv1("I", "20261215103000"),
            default_timezone="+15:00",
        )


def test_map_pv1_to_encounter_rejects_missing_or_unsupported_class():
    with pytest.raises(ValueError, match="PV1-2 patient class is required"):
        map_pv1_to_encounter(parse_pv1(""))

    with pytest.raises(ValueError, match="Unsupported PV1-2 patient class"):
        map_pv1_to_encounter(parse_pv1("R"))
