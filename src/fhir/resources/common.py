from typing import Optional, Union

from pydantic import BaseModel, Field


class Reference(BaseModel):
    reference: Optional[str] = Field(
        default=None, description="A literal reference to another resource"
    )
    type: Optional[str] = Field(
        default=None, description="The type the reference refers to"
    )
    display: Optional[str] = Field(
        default=None, description="Text alternative for the resource"
    )


class Coding(BaseModel):
    system: Optional[str] = Field(
        default=None, description="The identification of the code system"
    )
    version: Optional[str] = Field(
        default=None, description="The version of the code system"
    )
    code: Optional[str] = Field(default=None, description="The symbol in the system")
    display: Optional[str] = Field(
        default=None, description="Representation defined by the system"
    )
    userSelected: Optional[bool] = Field(
        default=None, description="Whether this coding was chosen by a user"
    )


class CodeableConcept(BaseModel):
    coding: Optional[list[Coding]] = Field(
        default=None, description="Code defined by a terminology system"
    )
    text: Optional[str] = Field(
        default=None, description="Plain text representation of the concept"
    )


class Quantity(BaseModel):
    value: Optional[Union[int, float]] = Field(
        default=None, description="Numerical value"
    )
    unit: Optional[str] = Field(
        default=None, description="Unit representation"
    )
    system: Optional[str] = Field(
        default=None, description="System that defines the unit"
    )
    code: Optional[str] = Field(
        default=None, description="Coded form of the unit"
    )


class Period(BaseModel):
    start: Optional[str] = Field(
        default=None, description="Starting time with inclusive boundary"
    )
    end: Optional[str] = Field(
        default=None, description="End time with inclusive boundary"
    )
