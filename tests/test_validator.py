from copy import deepcopy

from src.hl7.parser import parse_message
from src.hl7.validator import validate_message


def test_validate_message_accepts_parser_result():
    raw_message = (
        "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
        "ADT^A01|12345|P|2.5\n"
        "PID|1||123456"
    )

    assert validate_message(parse_message(raw_message)) == {
        "valid": True,
        "errors": [],
    }


def valid_message():
    return {
        "message_type": "ADT",
        "trigger_event": "A01",
        "message_control_id": "12345",
        "processing_id": "P",
        "version": "2.5",
        "segments": [
            {"segment": "MSH", "fields": []},
            {"segment": "PID", "fields": []},
        ],
    }


def test_validate_message_accepts_parser_output_shape():
    assert validate_message(valid_message()) == {"valid": True, "errors": []}


def test_validate_message_rejects_non_dictionary_input():
    result = validate_message("MSH|...")

    assert result == {
        "valid": False,
        "errors": ["Parsed message must be a dictionary"],
    }


def test_validate_message_rejects_empty_segments_and_invalid_segment_shapes():
    message = valid_message()
    message["segments"] = []

    result = validate_message(message)

    assert not result["valid"]
    assert "Message segments list must not be empty" in result["errors"]
    assert "Message must contain an MSH segment" in result["errors"]

    message["segments"] = [{"segment": "PID"}, None, {"segment": "bad"}]
    result = validate_message(message)

    assert not result["valid"]
    assert "Segment at index 1 must be a dictionary" in result["errors"]
    assert "Segment at index 2 must contain a valid segment identifier" in result["errors"]
    assert "Message must contain an MSH segment" in result["errors"]


def test_validate_message_requires_one_msh_at_the_start():
    message = valid_message()
    message["segments"].insert(0, {"segment": "EVN"})
    message["segments"].append({"segment": "MSH"})

    result = validate_message(message)

    assert not result["valid"]
    assert "MSH segment must be the first segment" in result["errors"]
    assert "Message must contain only one MSH segment" in result["errors"]


def test_validate_message_requires_all_top_level_metadata():
    message = deepcopy(valid_message())
    message["processing_id"] = ""
    del message["version"]

    result = validate_message(message)

    assert not result["valid"]
    assert "Metadata field 'processing_id' must be a non-empty string" in result["errors"]
    assert "Metadata field 'version' must be a non-empty string" in result["errors"]