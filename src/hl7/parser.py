from pathlib import Path
from pprint import pprint

from src.hl7.escape_handler import decode_escape_sequences


def get_delimiters(msh_segment):
    if len(msh_segment) < 8 or msh_segment[:3] != "MSH":
        raise ValueError("Invalid MSH segment: delimiters are missing")

    field_separator = msh_segment[3]
    encoding_characters = msh_segment[4:8]

    return {
        "field": field_separator,
        "component": encoding_characters[0],
        "repetition": encoding_characters[1],
        "escape": encoding_characters[2],
        "subcomponent": encoding_characters[3]
    }


def extract_message_metadata(msh_fields, delimiters):
    if len(msh_fields) <= 11:
        raise ValueError("MSH segment is missing required metadata fields")

    message_parts = msh_fields[8].split(delimiters["component"])
    if len(message_parts) < 2 or not message_parts[0] or not message_parts[1]:
        raise ValueError("MSH-9 must contain a message type and trigger event")
    if not msh_fields[9]:
        raise ValueError("MSH-10 message control ID is missing")
    if not msh_fields[10]:
        raise ValueError("MSH-11 processing ID is missing")
    if not msh_fields[11]:
        raise ValueError("MSH-12 version is missing")

    return {
        "message_type": message_parts[0],
        "trigger_event": message_parts[1],
        "message_control_id": msh_fields[9],
        "processing_id": msh_fields[10],
        "version": msh_fields[11],
    }


def _parse_field(field, delimiters):
    return [
        [
            [
                decode_escape_sequences(subcomponent, delimiters)
                for subcomponent in component.split(delimiters["subcomponent"])
            ]
            for component in repetition.split(delimiters["component"])
        ]
        for repetition in field.split(delimiters["repetition"])
    ]


def _parse_msh_segment(msh_fields, delimiters):
    fields = [
        [[[delimiters["field"]]]],
        [[[msh_fields[1]]]],
        *[_parse_field(field, delimiters) for field in msh_fields[2:]],
    ]
    return {"segment": "MSH", "fields": fields}


def _parse_segment(segment, delimiters):
    segment_parts = segment.split(delimiters["field"])
    return {
        "segment": segment_parts[0],
        "fields": [
            _parse_field(field, delimiters)
            for field in segment_parts[1:]
        ],
    }


def parse_message(raw_message):
    if not isinstance(raw_message, str):
        raise TypeError("Message must be a string")

    if not raw_message.strip():
        raise ValueError("Message cannot be empty")

    segments = raw_message.strip().splitlines()

    segments = [segment.strip() for segment in segments if segment.strip()]
    msh_index = next(
        (index for index, segment in enumerate(segments) if segment[:3] == "MSH"),
        None,
    )
    if msh_index is None:
        raise ValueError("Message must contain an MSH segment")

    msh_segment = segments[msh_index]
    delimiters = get_delimiters(msh_segment)
    msh_fields = msh_segment.split(delimiters["field"])
    metadata = extract_message_metadata(msh_fields, delimiters)
    parsed_msh = _parse_msh_segment(msh_fields, delimiters)
    parsed_segments = []

    for index, segment in enumerate(segments):
        if index == msh_index:
            parsed_segments.append(parsed_msh)
        else:
            parsed_segments.append(_parse_segment(segment, delimiters))

    return {
        "delimiters": delimiters,
        **metadata,
        "segments": parsed_segments,
    }


if __name__ == "__main__":
    sample_path = Path(__file__).resolve().parents[2] / "data" / "hl7_messages" / "sample_adt.hl7"
    sample_adt_message = sample_path.read_text(encoding="utf-8")
    pprint(parse_message(sample_adt_message), sort_dicts=False)
