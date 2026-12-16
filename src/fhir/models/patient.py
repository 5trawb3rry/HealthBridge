import re

from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional
import json
from pathlib import Path

from src.fhir.resources.common import CodeableConcept


_PATIENT_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "fhir_resources"
    / "patient.json"
)


class HumanName(BaseModel):
    use: Optional[str] = Field(
        default=None, description="The purpose of this name"
    )
    text: Optional[str] = Field(
        default=None, description="A full text representation of the name"
    )
    family: Optional[str] = Field(
        default=None, description="The family name (surname)"
    )
    given: Optional[list[str]] = Field(
        default=None, description="Given names (first names)"
    )

class Identifier(BaseModel):
    use: Optional[str] = Field(
        default=None, description="The purpose of this identifier"
    )
    type: Optional[CodeableConcept] = Field(
        default=None, description="The type of identifier"
    )
    system: Optional[str] = Field(
        default=None, description="The namespace for the identifier"
    )
    value: Optional[str] = Field(
        default=None, description="The value that is unique"
    )   


class Patient(BaseModel):
    resourceType: Literal["Patient"] = Field(
        description="The type of the FHIR resource"
    )

    identifier: Optional[list[Identifier]] = Field(
        default=None, description="An identifier for the patient")

    id: Optional[str] = Field(
        default=None, description="The logical id of the resource"
    )
    name: Optional[list[HumanName]] = Field(
        default=None, description="A name associated with the patient"
    )
    gender: Optional[Literal["male", "female", "other", "unknown"]] = Field(
        default=None, description="The gender of the patient"
    )

    @field_validator("birthDate")
    @classmethod
    def validate_birth_date(cls, v):
        if v is None:
            return v
        if not re.fullmatch(r"\d{4}(?:-\d{2}(?:-\d{2})?)?", v):
            raise ValueError("birthDate must use YYYY, YYYY-MM, or YYYY-MM-DD format")
        return v

    birthDate: Optional[str] = Field(
        default=None, description="The date of birth of the patient"
    )

with open(_PATIENT_PATH, "r") as f:
    patient_json = json.load(f)

patient = Patient.model_validate(patient_json)

