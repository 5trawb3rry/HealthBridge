from typing import Literal, Optional

from pydantic import BaseModel, Field

from src.fhir.resources.common import CodeableConcept, Quantity, Reference


class Observation(BaseModel):
    resourceType: Literal["Observation"] = Field(
        description="The type of the FHIR resource"
    )
    id: Optional[str] = Field(
        default=None, description="The logical id of the resource"
    )
    status: Literal[
        "registered",
        "preliminary",
        "final",
        "amended",
        "corrected",
        "cancelled",
        "entered-in-error",
        "unknown",
    ] = Field(description="The status of the observation")
    category: Optional[list[CodeableConcept]] = Field(
        default=None, description="Classification of the type of observation"
    )
    code: CodeableConcept = Field(
        description="Type of observation, such as a vital sign or laboratory result"
    )
    subject: Optional[Reference] = Field(
        default=None, description="The patient or other subject of the observation"
    )
    valueQuantity: Optional[Quantity] = Field(
        default=None, description="A quantity value for the observation"
    )
    valueString: Optional[str] = Field(
        default=None, description="A string value for the observation"
    )