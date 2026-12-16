import pytest

from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.bundle import Bundle
from src.fhir.resources.observation import Observation
from src.fhir.validator import validate_bundle_references, validate_resource


@pytest.mark.parametrize(
    ("resource_data", "expected_model"),
    [
        (
            {
                "resourceType": "Patient",
                "gender": "male",
                "birthDate": "1990-05-21",
            },
            Patient,
        ),
        (
            {
                "resourceType": "Encounter",
                "status": "finished",
                "class": {"code": "AMB"},
            },
            Encounter,
        ),
        (
            {
                "resourceType": "Observation",
                "status": "final",
                "code": {"text": "Heart rate"},
            },
            Observation,
        ),
        (
            {
                "resourceType": "Bundle",
                "type": "collection",
                "entry": [
                    {
                        "resource": {
                            "resourceType": "Patient",
                            "gender": "male",
                        }
                    }
                ],
            },
            Bundle,
        ),
    ],
)
def test_validate_resource_dispatches_by_resource_type(resource_data, expected_model):
    result = validate_resource(resource_data)

    assert result["valid"] is True
    assert result["errors"] == []
    assert isinstance(result["resource"], expected_model)


def test_validate_resource_returns_pydantic_errors_for_invalid_resource():
    result = validate_resource({"resourceType": "Patient", "gender": "invalid"})

    assert result["valid"] is False
    assert result["errors"]
    assert result["resource"] is None


@pytest.mark.parametrize(
    "resource_data",
    [
        {"resourceType": "Unsupported"},
        {"resourceType": []},
        {"gender": "male"},
    ],
)
def test_validate_resource_rejects_unsupported_or_missing_resource_type(
    resource_data,
):
    result = validate_resource(resource_data)

    assert result["valid"] is False
    assert result["errors"]
    assert result["resource"] is None


def test_validate_resource_rejects_non_dictionary_input():
    result = validate_resource("not a resource")

    assert result == {
        "valid": False,
        "errors": ["Resource must be a dictionary"],
        "resource": None,
    }


def _bundle_with_patient_and_encounter(patient_reference):
    return Bundle.model_validate(
        {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {
                    "resource": {
                        "resourceType": "Patient",
                        "id": "patient-001",
                        "gender": "male",
                    }
                },
                {
                    "resource": {
                        "resourceType": "Encounter",
                        "id": "enc-001",
                        "status": "finished",
                        "class": {"code": "AMB"},
                        "subject": {"reference": patient_reference},
                    }
                },
            ],
        }
    )


def test_validate_bundle_references_resolves_references_inside_bundle():
    bundle = _bundle_with_patient_and_encounter("Patient/patient-001")

    assert validate_bundle_references(bundle) == []


def test_validate_bundle_references_reports_unresolved_local_reference():
    bundle = _bundle_with_patient_and_encounter("Patient/patient-999")

    assert validate_bundle_references(bundle) == [
        {
            "source_resource": "Encounter/enc-001",
            "reference": "Patient/patient-999",
        }
    ]


def test_validate_bundle_references_checks_observation_subject():
    bundle = Bundle.model_validate(
        {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [
                {
                    "resource": {
                        "resourceType": "Observation",
                        "id": "obs-001",
                        "status": "final",
                        "code": {"text": "Heart rate"},
                        "subject": {"reference": "Patient/patient-999"},
                    }
                }
            ],
        }
    )

    assert validate_bundle_references(bundle) == [
        {
            "source_resource": "Observation/obs-001",
            "reference": "Patient/patient-999",
        }
    ]


@pytest.mark.parametrize(
    "reference",
    [
        "https://example.org/fhir/Patient/patient-999",
        "urn:uuid:12345678-1234-5678-1234-567812345678",
        "#contained-patient",
    ],
)
def test_validate_bundle_references_ignores_external_and_contained_references(
    reference,
):
    bundle = _bundle_with_patient_and_encounter(reference)

    assert validate_bundle_references(bundle) == []


def test_validate_bundle_references_resolves_versioned_relative_reference():
    bundle = _bundle_with_patient_and_encounter(
        "Patient/patient-001/_history/3"
    )

    assert validate_bundle_references(bundle) == []
