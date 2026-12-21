from typing import Any

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.converters.message_mapper import map_hl7_to_fhir
from src.fhir.validator import validate_resource
from src.hl7.parser import parse_message


router = APIRouter()


class HL7MessageRequest(BaseModel):
    message: str


@router.post("/hl7/parse", tags=["HL7"])
def parse_hl7_message(request: HL7MessageRequest) -> dict[str, Any]:
    try:
        return parse_message(request.message)
    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/hl7/convert", tags=["HL7"])
def convert_hl7_message(request: HL7MessageRequest) -> dict[str, Any]:
    try:
        parsed_message = parse_message(request.message)
        bundle = map_hl7_to_fhir(parsed_message)
        return bundle.model_dump(mode="json", by_alias=True, exclude_none=True)
    except (TypeError, ValueError) as error:
        raise HTTPException(status_code=400, detail=str(error)) from error


@router.post("/fhir/validate", tags=["FHIR"])
def validate_fhir_resource(resource: dict[str, Any]) -> dict[str, Any]:
    result = validate_resource(resource)
    validated_resource = result["resource"]
    if validated_resource is not None:
        result["resource"] = validated_resource.model_dump(
            mode="json", by_alias=True, exclude_none=True
        )
    return result