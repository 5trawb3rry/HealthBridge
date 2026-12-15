import re

from pydantic import BaseModel, Field, field_validator
from typing import Literal, Optional
import json
from pathlib import Path


class encounter(BaseModel):
    resourceType: Literal["Encounter"] = Field(
        default="Encounter", description="The type of the FHIR resource"
    )

    id: Optional[str] = Field(
        default=None, description="The logical id of the resource"
    )

    reference: Optional[str] = Field(
        default=None, description="Reference to the patient resource"
    )

    code: Optional[dict] = Field(
        default=None, description="The code representing the encounter"     
    )

    period: Optional[dict] = Field(
        default=None, description="The period of the encounter"
    )

