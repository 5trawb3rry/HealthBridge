import pytest
from pydantic import ValidationError

from src.fhir.models.patient import Identifier, Patient
from src.fhir.resources.common import CodeableConcept


def test_patient_requires_resource_type():
    with pytest.raises(ValidationError):
        Patient.model_validate({"id": "patient-001"})


def test_identifier_type_validates_as_codeable_concept():
    identifier = Identifier.model_validate(
        {
            "type": {
                "coding": [
                    {
                        "system": "http://terminology.hl7.org/CodeSystem/v2-0203",
                        "code": "MR",
                    }
                ]
            }
        }
    )

    assert isinstance(identifier.type, CodeableConcept)
    assert identifier.type.coding is not None
    assert identifier.type.coding[0].code == "MR"
