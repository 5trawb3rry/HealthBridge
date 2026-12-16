import pytest

from src.converters.patient_mapper import map_pid_to_patient
from src.fhir.models.patient import Patient
from src.hl7.parser import parse_message


def parse_pid(pid_text):
    message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ADT^A01|12345|P|2.5\n"
        f"{pid_text}"
    )
    return parse_message(message)["segments"][1]


def test_map_pid_to_patient_maps_sample_pid_segment():
    patient = map_pid_to_patient(
        parse_pid("PID|1||123456^^^HOSPITAL||DOE^JOHN||19900101|M")
    )

    assert isinstance(patient, Patient)
    assert patient.identifier[0].value == "123456"
    assert patient.name[0].family == "DOE"
    assert patient.name[0].given == ["JOHN"]
    assert patient.birthDate == "1990-01-01"
    assert patient.gender == "male"


def test_map_pid_to_patient_preserves_repeated_identifiers_and_names():
    patient = map_pid_to_patient(
        parse_pid("PID|1||123456^^^HOSPITAL~789012^^^CLINIC||DOE^JOHN^JAMES~SMITH^JANE")
    )

    assert [identifier.value for identifier in patient.identifier] == [
        "123456",
        "789012",
    ]
    assert [name.family for name in patient.name] == ["DOE", "SMITH"]
    assert patient.name[0].given == ["JOHN", "JAMES"]
    assert patient.name[1].given == ["JANE"]


def test_map_pid_to_patient_omits_empty_optional_fields():
    patient = map_pid_to_patient(parse_pid("PID|1|||||||"))

    assert patient.identifier is None
    assert patient.name is None
    assert patient.birthDate is None
    assert patient.gender is None


@pytest.mark.parametrize(
    ("hl7_code", "fhir_gender"),
    [
        ("F", "female"),
        ("O", "other"),
        ("U", "unknown"),
        ("N", "unknown"),
        ("A", "other"),
        ("X", "other"),
    ],
)
def test_map_pid_to_patient_converts_administrative_sex(hl7_code, fhir_gender):
    patient = map_pid_to_patient(
        parse_pid(f"PID|1|||||||{hl7_code}")
    )

    assert patient.gender == fhir_gender


def test_map_pid_to_patient_rejects_unsupported_administrative_sex():
    with pytest.raises(ValueError, match="Unsupported HL7 PID-8"):
        map_pid_to_patient(parse_pid("PID|1|||||||Z"))


def test_map_pid_to_patient_formats_and_validates_birth_date():
    patient = map_pid_to_patient(parse_pid("PID|1||||||199005|"))

    assert patient.birthDate == "1990-05"

    with pytest.raises(ValueError, match="Invalid HL7 PID-7"):
        map_pid_to_patient(parse_pid("PID|1||||||19900230|"))
