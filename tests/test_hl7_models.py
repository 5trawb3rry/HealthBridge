import pytest

from src.hl7.message import HL7Message
from src.hl7.segments import HL7Segment


def valid_delimiters():
    return {
        "field": "|",
        "component": "^",
        "repetition": "~",
        "escape": "\\",
        "subcomponent": "&",
    }


def test_create_hl7_segment_with_parsed_fields():
    segment = HL7Segment(
        segment_id="PID",
        fields=[[[["12345"]]], [[["DOE"], ["JANE"]]]],
    )

    assert segment.segment_id == "PID"
    assert segment.fields == [[[["12345"]]], [[["DOE"], ["JANE"]]]]


def test_create_hl7_message():
    msh = HL7Segment(segment_id="MSH", fields=[[[["|"]]]])
    pid = HL7Segment(segment_id="PID", fields=[[[["12345"]]]])

    message = HL7Message(
        message_type="ADT",
        trigger_event="A01",
        message_control_id="12345",
        processing_id="P",
        version="2.5",
        delimiters=valid_delimiters(),
        segments=[msh, pid],
    )

    assert message.message_type == "ADT"
    assert message.segments == [msh, pid]


def test_segment_rejects_invalid_identifier_and_field_structure():
    with pytest.raises(ValueError, match="three uppercase alphanumeric"):
        HL7Segment(segment_id="pid", fields=[])

    with pytest.raises(TypeError, match="Field 0 must be a list"):
        HL7Segment(segment_id="PID", fields=["not parsed fields"])


def test_message_rejects_invalid_metadata_delimiters_and_segments():
    with pytest.raises(TypeError, match="message_type must be a string"):
        HL7Message(
            message_type=1,
            trigger_event="A01",
            message_control_id="12345",
            processing_id="P",
            version="2.5",
            delimiters=valid_delimiters(),
            segments=[HL7Segment("MSH", [])],
        )

    with pytest.raises(ValueError, match="Delimiter 'field'"):
        HL7Message(
            message_type="ADT",
            trigger_event="A01",
            message_control_id="12345",
            processing_id="P",
            version="2.5",
            delimiters={**valid_delimiters(), "field": "||"},
            segments=[HL7Segment("MSH", [])],
        )

    with pytest.raises(TypeError, match="only HL7Segment instances"):
        HL7Message(
            message_type="ADT",
            trigger_event="A01",
            message_control_id="12345",
            processing_id="P",
            version="2.5",
            delimiters=valid_delimiters(),
            segments=[{"segment": "MSH", "fields": []}],
        )
