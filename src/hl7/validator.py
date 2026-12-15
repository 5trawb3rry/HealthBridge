import re


_SEGMENT_ID_PATTERN = re.compile(r"[A-Z0-9]{3}")
_REQUIRED_METADATA_FIELDS = (
    "message_type",
    "trigger_event",
    "message_control_id",
    "processing_id",
    "version",
)


def validate_message(parsed_message):
    """Validate a parsed HL7 v2 message object and return its errors."""
    if not isinstance(parsed_message, dict):
        return {
            "valid": False,
            "errors": ["Parsed message must be a dictionary"],
        }

    errors = []

    for field in _REQUIRED_METADATA_FIELDS:
        value = parsed_message.get(field)
        if not isinstance(value, str) or not value.strip():
            errors.append(f"Metadata field '{field}' must be a non-empty string")

    segments = parsed_message.get("segments")
    if not isinstance(segments, list):
        errors.append("Message must contain a segments list")
        segments = []
    elif not segments:
        errors.append("Message segments list must not be empty")

    msh_positions = []
    for index, segment in enumerate(segments):
        if not isinstance(segment, dict):
            errors.append(f"Segment at index {index} must be a dictionary")
            continue

        identifier = segment.get("segment")
        if (
            not isinstance(identifier, str)
            or not _SEGMENT_ID_PATTERN.fullmatch(identifier)
        ):
            errors.append(
                f"Segment at index {index} must contain a valid segment identifier"
            )
            continue

        if identifier == "MSH":
            msh_positions.append(index)

    if not msh_positions:
        errors.append("Message must contain an MSH segment")
    else:
        if msh_positions[0] != 0:
            errors.append("MSH segment must be the first segment")
        if len(msh_positions) > 1:
            errors.append("Message must contain only one MSH segment")

    return {"valid": not errors, "errors": errors}
