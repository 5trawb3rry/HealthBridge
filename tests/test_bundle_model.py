import pytest
from pydantic import ValidationError

from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.bundle import Bundle
from src.fhir.resources.observation import Observation


def test_bundle_model_validate_uses_resource_type_to_select_resource_model():
    bundle = Bundle.model_validate(
        {
            "resourceType": "Bundle",
            "type": "transaction",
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
                        "id": "encounter-001",
                        "status": "finished",
                        "class": {"code": "AMB"},
                    }
                },
                {
                    "resource": {
                        "resourceType": "Observation",
                        "id": "observation-001",
                        "status": "final",
                        "code": {"text": "Heart rate"},
                    }
                },
            ],
        }
    )

    assert isinstance(bundle.entry[0].resource, Patient)
    assert isinstance(bundle.entry[1].resource, Encounter)
    assert isinstance(bundle.entry[2].resource, Observation)


def test_bundle_model_dump_serializes_entry_resources():
    bundle = Bundle.model_validate(
        {
            "type": "collection",
            "entry": [
                {"resource": {"resourceType": "Patient", "id": "patient-001"}},
                {
                    "resource": {
                        "resourceType": "Encounter",
                        "id": "encounter-001",
                        "status": "finished",
                        "class": {"code": "AMB"},
                    }
                },
            ],
        }
    )

    serialized = bundle.model_dump()

    assert serialized["resourceType"] == "Bundle"
    assert serialized["entry"][0]["resource"]["resourceType"] == "Patient"
    assert serialized["entry"][1]["resource"]["resourceType"] == "Encounter"
    assert serialized["entry"][1]["resource"]["status"] == "finished"


def test_bundle_rejects_resource_with_unknown_resource_type():
    with pytest.raises(ValidationError, match="Input tag"):
        Bundle.model_validate(
            {
                "type": "transaction",
                "entry": [{"resource": {"resourceType": "Unknown"}}],
            }
        )


def test_bundle_rejects_unsupported_type():
    with pytest.raises(ValidationError):
        Bundle.model_validate({"type": "invalid"})
