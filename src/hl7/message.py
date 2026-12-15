from dataclasses import dataclass
from typing import Dict, List

from src.hl7.segments import HL7Segment


_REQUIRED_DELIMITERS = (
    "field",
    "component",
    "repetition",
    "escape",
    "subcomponent",
)


@dataclass
class HL7Message:
    message_type: str
    trigger_event: str
    message_control_id: str
    processing_id: str
    version: str
    delimiters: Dict[str, str]
    segments: List[HL7Segment]

    def __post_init__(self):
        for field_name in (
            "message_type",
            "trigger_event",
            "message_control_id",
            "processing_id",
            "version",
        ):
            value = getattr(self, field_name)
            if not isinstance(value, str):
                raise TypeError(f"{field_name} must be a string")
            if not value.strip():
                raise ValueError(f"{field_name} must not be empty")

        if not isinstance(self.delimiters, dict):
            raise TypeError("Delimiters must be a dictionary")
        for name in _REQUIRED_DELIMITERS:
            delimiter = self.delimiters.get(name)
            if not isinstance(delimiter, str) or len(delimiter) != 1:
                raise ValueError(
                    f"Delimiter '{name}' must be a one-character string"
                )

        if not isinstance(self.segments, list):
            raise TypeError("Segments must be a list")
        if not self.segments:
            raise ValueError("Message must contain at least one segment")
        if not all(isinstance(segment, HL7Segment) for segment in self.segments):
            raise TypeError("Segments must contain only HL7Segment instances")