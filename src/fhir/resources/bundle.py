from typing import Literal, Optional, Union

from pydantic import BaseModel, Field

from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.observation import Observation


class BundleEntry(BaseModel):
    resource: Union[Patient, Encounter, Observation] = Field(
        discriminator="resourceType"
    )


class Bundle(BaseModel):
    resourceType: Literal["Bundle"] = Field(
        default="Bundle", description="The type of the FHIR resource"
    )
    type: Literal[
        "document",
        "message",
        "transaction",
        "transaction-response",
        "batch",
        "batch-response",
        "history",
        "searchset",
        "collection",
    ] = Field(description="The purpose of the bundle")
    entry: Optional[list[BundleEntry]] = Field(
        default=None, description="Resources or other entries in the bundle"
    )
