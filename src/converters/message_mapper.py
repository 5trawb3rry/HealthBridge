from typing import Any

from src.converters.encounter_mapper import map_pv1_to_encounter
from src.converters.observation_mapper import map_obx_to_observation
from src.converters.patient_mapper import map_pid_to_patient
from src.fhir.resources.bundle import Bundle


def map_hl7_to_fhir(hl7_message: dict[str, Any]) -> Bundle:
    if not isinstance(hl7_message, dict):
        raise TypeError("HL7 message must be a dictionary")

    segments = hl7_message.get("segments")
    if not isinstance(segments, list):
        raise TypeError("Parsed HL7 message must contain a segments list")

    resources = []
    for segment in segments:
        if not isinstance(segment, dict):
            raise TypeError("Parsed HL7 segments must be dictionaries")

        segment_id = segment.get("segment")
        if segment_id == "PID":
            resources.append(map_pid_to_patient(segment))
        elif segment_id == "PV1":
            resources.append(map_pv1_to_encounter(segment))
        elif segment_id == "OBX":
            resources.append(map_obx_to_observation(segment))

    return Bundle.model_validate(
        {
            "resourceType": "Bundle",
            "type": "collection",
            "entry": [{"resource": resource} for resource in resources],
        }
    )
