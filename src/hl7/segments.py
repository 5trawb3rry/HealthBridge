import re
from dataclasses import dataclass
from typing import List


_SEGMENT_ID_PATTERN = re.compile(r"[A-Z0-9]{3}")

HL7Component = List[str]
HL7Repetition = List[HL7Component]
HL7Field = List[HL7Repetition]
HL7Fields = List[HL7Field]


@dataclass
class HL7Segment:
    segment_id: str
    fields: HL7Fields

    def __post_init__(self):
        if not isinstance(self.segment_id, str):
            raise TypeError("Segment identifier must be a string")
        if not _SEGMENT_ID_PATTERN.fullmatch(self.segment_id):
            raise ValueError(
                "Segment identifier must be three uppercase alphanumeric characters"
            )
        if not isinstance(self.fields, list):
            raise TypeError("Segment fields must be a list")

        for field_index, field in enumerate(self.fields):
            if not isinstance(field, list):
                raise TypeError(f"Field {field_index} must be a list of repetitions")
            if not field:
                raise ValueError(f"Field {field_index} must contain a repetition")

            for repetition_index, repetition in enumerate(field):
                if not isinstance(repetition, list):
                    raise TypeError(
                        f"Repetition {repetition_index} in field {field_index} "
                        "must be a list of components"
                    )
                if not repetition:
                    raise ValueError(
                        f"Repetition {repetition_index} in field {field_index} "
                        "must contain a component"
                    )

                for component_index, component in enumerate(repetition):
                    if not isinstance(component, list):
                        raise TypeError(
                            f"Component {component_index} in field {field_index}, "
                            f"repetition {repetition_index} must be a list"
                        )
                    if not component:
                        raise ValueError(
                            f"Component {component_index} in field {field_index}, "
                            f"repetition {repetition_index} must contain a subcomponent"
                        )
                    if not all(isinstance(value, str) for value in component):
                        raise TypeError("Subcomponent values must be strings")