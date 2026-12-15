import pytest
from pydantic import ValidationError

from src.fhir.models.encounter import Encounter
from src.fhir.resources.common import CodeableConcept, Coding, Period, Reference


@pytest.mark.parametrize(
    "status",
    [
        "planned",
        "in-progress",
        "on-hold",
        "discharged",
        "completed",
        "cancelled",
        "discontinued",
        "entered-in-error",
        "unknown",
    ],
)
def test_encounter_accepts_fhir_r4_statuses(status):
    encounter = Encounter(status=status)

    assert encounter.status == status


def test_encounter_rejects_unsupported_status():
    with pytest.raises(ValidationError):
        Encounter(status="scheduled")


def test_encounter_validates_subject_and_period_as_common_models():
    encounter = Encounter(
        status="in-progress",
        subject={"reference": "Patient/123"},
        period={"start": "2026-12-15T10:00:00Z"},
    )

    assert isinstance(encounter.subject, Reference)
    assert isinstance(encounter.period, Period)
    assert encounter.subject.reference == "Patient/123"
    assert encounter.period.start == "2026-12-15T10:00:00Z"


def test_encounter_model_validate_builds_nested_coding_models():
    encounter = Encounter.model_validate(
        {
            "status": "in-progress",
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": "IMP",
            },
            "type": {
                "coding": [{"system": "http://snomed.info/sct", "code": "308335008"}],
                "text": "Patient encounter procedure",
            },
        }
    )

    assert isinstance(encounter.class_, Coding)
    assert isinstance(encounter.type, CodeableConcept)
    assert encounter.type.coding is not None
    assert isinstance(encounter.type.coding[0], Coding)
    assert encounter.class_.code == "IMP"
    assert encounter.type.text == "Patient encounter procedure"


def test_encounter_model_dump_serializes_the_fhir_class_alias():
    encounter = Encounter.model_validate(
        {
            "status": "completed",
            "class": {"code": "AMB"},
            "type": {"coding": [{"code": "consult"}]},
        }
    )

    serialized = encounter.model_dump()

    assert serialized["class"]["code"] == "AMB"
    assert "class_" not in serialized
    assert serialized["type"]["coding"][0]["code"] == "consult"
