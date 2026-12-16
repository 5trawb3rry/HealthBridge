from typing import Any, Iterator

from pydantic import BaseModel, ValidationError

from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.bundle import Bundle
from src.fhir.resources.common import Reference
from src.fhir.resources.observation import Observation


_RESOURCE_MODELS: dict[str, type[BaseModel]] = {
    "Patient": Patient,
    "Encounter": Encounter,
    "Observation": Observation,
    "Bundle": Bundle,
}


def validate_resource(resource: object) -> dict[str, Any]:
    if not isinstance(resource, dict):
        return {
            "valid": False,
            "errors": ["Resource must be a dictionary"],
            "resource": None,
        }

    resource_type = resource.get("resourceType")
    if not isinstance(resource_type, str):
        return {
            "valid": False,
            "errors": [f"Unsupported or missing resourceType: {resource_type!r}"],
            "resource": None,
        }

    model = _RESOURCE_MODELS.get(resource_type)
    if model is None:
        return {
            "valid": False,
            "errors": [f"Unsupported or missing resourceType: {resource_type!r}"],
            "resource": None,
        }

    try:
        validated_resource = model.model_validate(resource)
    except ValidationError as error:
        return {
            "valid": False,
            "errors": error.errors(),
            "resource": None,
        }

    return {
        "valid": True,
        "errors": [],
        "resource": validated_resource,
    }


def _iter_references(value: Any) -> Iterator[Reference]:
    if isinstance(value, Reference):
        yield value
    elif isinstance(value, BaseModel):
        for field_value in value.__dict__.values():
            yield from _iter_references(field_value)
    elif isinstance(value, dict):
        for field_value in value.values():
            yield from _iter_references(field_value)
    elif isinstance(value, (list, tuple)):
        for field_value in value:
            yield from _iter_references(field_value)


def _local_reference_target(reference: str) -> tuple[str, str] | None:
    if reference.startswith(("/", "#")):
        return None

    parts = reference.split("/")
    if len(parts) == 2 and all(parts):
        return parts[0], parts[1]
    if len(parts) == 4 and parts[2] == "_history" and all(parts):
        return parts[0], parts[1]
    return None


def validate_bundle_references(bundle: Bundle) -> list[dict[str, str]]:
    """Return unresolved Bundle-local references; external references are ignored."""
    entries = bundle.entry or []
    resources = [entry.resource for entry in entries]
    resource_keys = {
        (resource.resourceType, resource.id)
        for resource in resources
        if resource.id is not None
    }

    unresolved: list[dict[str, str]] = []
    for resource in resources:
        source = (
            f"{resource.resourceType}/{resource.id}"
            if resource.id is not None
            else resource.resourceType
        )
        for reference in _iter_references(resource):
            target_value = reference.reference
            if target_value is None:
                continue

            target = _local_reference_target(target_value)
            if target is not None and target not in resource_keys:
                unresolved.append(
                    {
                        "source_resource": source,
                        "reference": target_value,
                    }
                )

    return unresolved