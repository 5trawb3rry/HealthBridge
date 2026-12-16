import pytest
from pydantic import ValidationError

from src.fhir.models.encounter import Encounter
from src.fhir.resources.common import CodeableConcept, Coding, Period, Reference


@pytest.mark.parametrize(
    "status",
    [
        "planned",
        "arrived",
        "triaged",
        "in-progress",
        "onleave",
        "finished",
        "cancelled",
        "entered-in-error",
        "unknown",
    ],
)
def test_encounter_accepts_fhir_r4_statuses(status):
    encounter = Encounter.model_validate(
        {
            "resourceType": "Encounter",
            "status": status,
            "class": {"code": "AMB"},
        }
    )

    assert encounter.status == status


def test_encounter_rejects_unsupported_status():
    with pytest.raises(ValidationError):
        Encounter.model_validate(
            {
                "resourceType": "Encounter",
                "status": "scheduled",
                "class": {"code": "AMB"},
            }
        )


def test_encounter_validates_subject_and_period_as_common_models():
    encounter = Encounter.model_validate(
        {
            "resourceType": "Encounter",
            "status": "in-progress",
            "class": {"code": "AMB"},
            "subject": {"reference": "Patient/123"},
            "period": {"start": "2026-12-15T10:00:00Z"},
        }
    )

    assert isinstance(encounter.subject, Reference)
    assert isinstance(encounter.period, Period)
    assert encounter.subject.reference == "Patient/123"
    assert encounter.period.start == "2026-12-15T10:00:00Z"


def test_encounter_model_validate_builds_nested_coding_models():
    encounter = Encounter.model_validate(
        {
            "resourceType": "Encounter",
            "status": "in-progress",
            "class": {
                "system": "http://terminology.hl7.org/CodeSystem/v3-ActCode",
                "code": "IMP",
            },
            "type": [
                {
                    "coding": [
                        {
                            "system": "http://snomed.info/sct",
                            "code": "308335008",
                        }
                    ],
                    "text": "Patient encounter procedure",
                }
            ],
        }
    )

    assert isinstance(encounter.class_, Coding)
    assert encounter.type is not None
    assert isinstance(encounter.type[0], CodeableConcept)
    assert encounter.type[0].coding is not None
    assert isinstance(encounter.type[0].coding[0], Coding)
    assert encounter.class_.code == "IMP"
    assert encounter.type[0].text == "Patient encounter procedure"


def test_encounter_model_dump_serializes_the_fhir_class_alias():
    encounter = Encounter.model_validate(
        {
            "resourceType": "Encounter",
            "status": "finished",
            "class": {"code": "AMB"},
            "type": [{"coding": [{"code": "consult"}]}],
        }
    )

    serialized = encounter.model_dump()

    assert serialized["class"]["code"] == "AMB"
    assert "class_" not in serialized
    assert serialized["type"][0]["coding"][0]["code"] == "consult"


@pytest.mark.parametrize(
    "encounter",
    [
        {"status": "finished", "class": {"code": "AMB"}},
        {"resourceType": "Encounter", "status": "finished"},
    ],
)
def test_encounter_requires_resource_type_and_class(encounter):
    with pytest.raises(ValidationError):
        Encounter.model_validate(encounter)


def test_encounter_type_must_be_a_list():
    with pytest.raises(ValidationError):
        Encounter.model_validate(
            {
                "resourceType": "Encounter",
                "status": "finished",
                "class": {"code": "AMB"},
                "type": {"text": "Consultation"},
            }
        )
