import pytest
from pydantic import ValidationError

from src.fhir.resources.common import CodeableConcept, Coding, Quantity, Reference
from src.fhir.resources.observation import Observation


@pytest.mark.parametrize(
    "status",
    [
        "registered",
        "preliminary",
        "final",
        "amended",
        "corrected",
        "cancelled",
        "entered-in-error",
        "unknown",
    ],
)
def test_observation_accepts_fhir_r4_statuses(status):
    observation = Observation.model_validate(
        {
            "resourceType": "Observation",
            "status": status,
            "code": {"text": "Heart rate"},
        }
    )

    assert observation.status == status


def test_observation_rejects_unsupported_status():
    with pytest.raises(ValidationError):
        Observation.model_validate(
            {
                "resourceType": "Observation",
                "status": "in-progress",
                "code": {"text": "Heart rate"},
            }
        )


def test_observation_validates_nested_category_code_and_subject():
    observation = Observation.model_validate(
        {
            "resourceType": "Observation",
            "id": "obs-001",
            "status": "final",
            "category": [
                {
                    "coding": [
                        {
                            "system": (
                                "http://terminology.hl7.org/CodeSystem/"
                                "observation-category"
                            ),
                            "code": "vital-signs",
                            "display": "Vital Signs",
                        }
                    ]
                }
            ],
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "8867-4",
                        "display": "Heart rate",
                    }
                ]
            },
            "subject": {"reference": "Patient/ex-patient"},
        }
    )

    assert observation.resourceType == "Observation"
    assert observation.id == "obs-001"
    assert isinstance(observation.category[0], CodeableConcept)
    assert isinstance(observation.category[0].coding[0], Coding)
    assert isinstance(observation.code, CodeableConcept)
    assert isinstance(observation.code.coding[0], Coding)
    assert isinstance(observation.subject, Reference)
    assert observation.subject.reference == "Patient/ex-patient"


def test_observation_model_dump_serializes_nested_models():
    observation = Observation.model_validate(
        {
            "resourceType": "Observation",
            "status": "final",
            "category": [{"coding": [{"code": "vital-signs"}]}],
            "code": {"coding": [{"code": "8867-4"}]},
            "subject": {"reference": "Patient/123"},
        }
    )

    serialized = observation.model_dump()

    assert serialized["category"][0]["coding"][0]["code"] == "vital-signs"
    assert serialized["code"]["coding"][0]["code"] == "8867-4"
    assert serialized["subject"]["reference"] == "Patient/123"


def test_observation_model_validate_builds_nested_quantity():
    observation = Observation.model_validate(
        {
            "resourceType": "Observation",
            "id": "obs-001",
            "status": "final",
            "code": {
                "coding": [
                    {
                        "system": "http://loinc.org",
                        "code": "8867-4",
                        "display": "Heart rate",
                    }
                ]
            },
            "subject": {"reference": "Patient/ex-patient"},
            "valueQuantity": {
                "value": 72,
                "unit": "beats/minute",
                "system": "http://unitsofmeasure.org",
                "code": "/min",
            },
        }
    )

    assert isinstance(observation.valueQuantity, Quantity)
    assert observation.valueQuantity.value == 72
    assert observation.valueQuantity.unit == "beats/minute"
    assert observation.valueQuantity.model_dump() == {
        "value": 72,
        "unit": "beats/minute",
        "system": "http://unitsofmeasure.org",
        "code": "/min",
    }


@pytest.mark.parametrize("value", [72, 72.5])
def test_quantity_accepts_integer_and_float_values(value):
    observation = Observation.model_validate(
        {
            "resourceType": "Observation",
            "status": "final",
            "code": {"text": "Measurement"},
            "valueQuantity": {"value": value},
        }
    )

    assert observation.valueQuantity is not None
    assert observation.valueQuantity.value == value


def test_observation_requires_resource_type():
    with pytest.raises(ValidationError):
        Observation.model_validate(
            {"status": "final", "code": {"text": "Heart rate"}}
        )
