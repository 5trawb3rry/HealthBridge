import pytest

from src.converters.observation_mapper import map_obx_to_observation
from src.fhir.resources.observation import Observation
from src.hl7.parser import parse_message


def parse_obx(obx_text):
    message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ORU^R01|12345|P|2.5\n"
        f"{obx_text}"
    )
    return parse_message(message)["segments"][1]


def test_map_obx_to_observation_maps_numeric_example():
    observation = map_obx_to_observation(
        parse_obx("OBX|1|NM|GLU^Glucose||95|mg/dL||N|||F")
    )

    assert isinstance(observation, Observation)
    assert observation.resourceType == "Observation"
    assert observation.status == "final"
    assert observation.code.text == "Glucose"
    assert observation.code.coding[0].code == "GLU"
    assert observation.valueQuantity.value == 95
    assert observation.valueQuantity.unit == "mg/dL"


def test_map_obx_to_observation_maps_known_coding_systems():
    observation = map_obx_to_observation(
        parse_obx(
            "OBX|1|NM|GLU^Glucose^LN||95|mg/dL^milligrams per deciliter^UCUM"
            "||N|||F"
        )
    )

    assert observation.code.coding[0].system == "http://loinc.org"
    assert observation.valueQuantity.unit == "milligrams per deciliter"
    assert observation.valueQuantity.code == "mg/dL"
    assert observation.valueQuantity.system == "http://unitsofmeasure.org"


@pytest.mark.parametrize(
    ("value_type", "expected_value"),
    [
        ("ST", "Positive"),
        ("TX", "No abnormal findings"),
    ],
)
def test_map_obx_to_observation_maps_string_value_types(value_type, expected_value):
    observation = map_obx_to_observation(
        parse_obx(f"OBX|1|{value_type}|TEST^Test Result||{expected_value}||||||F")
    )

    assert observation.valueString == expected_value
    assert observation.valueQuantity is None


@pytest.mark.parametrize(
    ("result_status", "expected_status"),
    [
        ("P", "preliminary"),
        ("C", "corrected"),
        ("D", "entered-in-error"),
    ],
)
def test_map_obx_to_observation_maps_result_status(result_status, expected_status):
    observation = map_obx_to_observation(
        parse_obx(f"OBX|1|ST|TEST^Test Result||value||||||{result_status}")
    )

    assert observation.status == expected_status


def test_map_obx_to_observation_rejects_unsupported_value_type():
    with pytest.raises(ValueError, match="Unsupported OBX-2"):
        map_obx_to_observation(parse_obx("OBX|1|SI|TEST^Test||1||||||F"))


def test_map_obx_to_observation_rejects_invalid_numeric_value():
    with pytest.raises(ValueError, match="Invalid OBX-5 numeric value"):
        map_obx_to_observation(
            parse_obx("OBX|1|NM|GLU^Glucose||not-a-number|mg/dL||N|||F")
        )
