import pytest

from src.fhir.resources.patient import (
    display_patient_resource,
    validate_patient_resource,
)


@pytest.mark.parametrize("gender", ["male", "female", "other", "unknown"])
def test_validate_patient_resource_accepts_fhir_genders(gender):
    patient = {"resourceType": "Patient", "gender": gender}

    assert validate_patient_resource(patient) is patient


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("resourceType", 1),
        ("id", 1),
        ("name", "John"),
        ("gender", []),
        ("birthDate", 19230725),
    ],
)
def test_validate_patient_resource_rejects_invalid_field_types(field, value):
    patient = {"resourceType": "Patient", field: value}

    with pytest.raises(TypeError):
        validate_patient_resource(patient)


def test_validate_patient_resource_rejects_unsupported_gender():
    with pytest.raises(ValueError, match="gender must be one of"):
        validate_patient_resource({"resourceType": "Patient", "gender": "unknown-value"})


def test_display_patient_resource_prints_all_names_and_handles_missing_optional_fields(
    capsys,
):
    patient = validate_patient_resource(
        {
            "resourceType": "Patient",
            "name": [
                {"use": "usual", "given": ["John"], "family": "Schmidt"},
                {"given": ["Jack"]},
            ],
        }
    )

    display_patient_resource(patient)

    output = capsys.readouterr().out
    assert "usual: John Schmidt" in output
    assert "unspecified: Jack" in output
    assert "Patient gender: Not provided" in output
    assert "Patient birth date: Not provided" in output


def test_display_patient_resource_handles_missing_name():
    patient = validate_patient_resource({"resourceType": "Patient"})

    display_patient_resource(patient)
