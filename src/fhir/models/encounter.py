from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

from src.fhir.resources.common import CodeableConcept, Coding, Period, Reference


class Encounter(BaseModel):
    model_config = ConfigDict(serialize_by_alias=True)

    resourceType: Literal["Encounter"] = Field(
        description="The type of the FHIR resource"
    )
    id: Optional[str] = Field(
        default=None, description="The logical id of the resource"
    )
    status: Literal[
        "planned",
        "arrived",
        "triaged",
        "in-progress",
        "onleave",
        "finished",
        "cancelled",
        "entered-in-error",
        "unknown",
    ] = Field(description="The status of the encounter")
    subject: Optional[Reference] = Field(
        default=None, description="The patient or group involved in the encounter"
    )
    period: Optional[Period] = Field(
        default=None, description="The period during which the encounter occurred"
    )
    class_: Coding = Field(
        alias="class", description="Classification of the encounter"
    )
    type: Optional[list[CodeableConcept]] = Field(
        default=None, description="Specific types of the encounter"
    )
