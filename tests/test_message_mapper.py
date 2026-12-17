import pytest

from src.converters.message_mapper import map_hl7_to_fhir
from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.bundle import Bundle
from src.fhir.resources.observation import Observation
from src.hl7.parser import parse_message


TEST_MESSAGE = (
    "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
    "ADT^A01|12345|P|2.5\n"
    "PID|1||123456^^^HOSPITAL||DOE^JOHN||19900101|M\n"
    "PV1|1|I|WARD^101^A\n"
    "OBX|1|NM|GLU^Glucose||95|mg/dL|||N||F"
)


def test_map_hl7_to_fhir_builds_collection_bundle():
    bundle = map_hl7_to_fhir(parse_message(TEST_MESSAGE))

    assert isinstance(bundle, Bundle)
    assert bundle.resourceType == "Bundle"
    assert bundle.type == "collection"
    assert bundle.entry is not None
    assert len(bundle.entry) == 3
    assert isinstance(bundle.entry[0].resource, Patient)
    assert isinstance(bundle.entry[1].resource, Encounter)
    assert isinstance(bundle.entry[2].resource, Observation)

    patient = bundle.entry[0].resource
    encounter = bundle.entry[1].resource
    observation = bundle.entry[2].resource

    assert patient.identifier[0].value == "123456"
    assert patient.name[0].family == "DOE"
    assert encounter.class_.code == "IMP"
    assert encounter.status == "unknown"
    assert observation.status == "final"
    assert observation.valueQuantity.value == 95
    assert observation.valueQuantity.unit == "mg/dL"


def test_map_hl7_to_fhir_ignores_unknown_segments():
    parsed_message = parse_message(TEST_MESSAGE)
    parsed_message["segments"].insert(
        2,
        {"segment": "ZXX", "fields": []},
    )

    bundle = map_hl7_to_fhir(parsed_message)

    assert bundle.entry is not None
    assert len(bundle.entry) == 3


@pytest.mark.parametrize(
    "hl7_message",
    [
        "not a parsed message",
        {},
        {"segments": "not a list"},
        {"segments": ["not a segment"]},
    ],
)
def test_map_hl7_to_fhir_rejects_invalid_parser_output(hl7_message):
    with pytest.raises(TypeError):
        map_hl7_to_fhir(hl7_message)
