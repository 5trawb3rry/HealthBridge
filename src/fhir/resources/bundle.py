from typing import Any, Literal, Optional, Union
from uuid import uuid4

from pydantic import BaseModel, Field

from src.fhir.models.encounter import Encounter
from src.fhir.models.patient import Patient
from src.fhir.resources.observation import Observation


class BundleEntry(BaseModel):
    resource: Union[Patient, Encounter, Observation] = Field(
        discriminator="resourceType"
    )
    fullUrl: Optional[str] = Field(
        default=None, description="Absolute URI for this entry"
    )
    request: Optional["BundleEntryRequest"] = Field(
        default=None, description="Transaction request for this entry"
    )


class BundleEntryRequest(BaseModel):
    method: Literal["POST"] = Field(description="HTTP method for this entry")
    url: str = Field(description="Relative URL for this entry")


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


def _reference_target(reference: str) -> tuple[str, str] | None:
    parts = reference.split("/")
    if len(parts) == 2 and all(parts):
        return parts[0], parts[1]
    if len(parts) == 4 and parts[2] == "_history" and all(parts):
        return parts[0], parts[1]
    return None


def _rewrite_references(value: Any, full_urls: dict[tuple[str, str], str]) -> Any:
    if isinstance(value, dict):
        rewritten = {
            key: _rewrite_references(item, full_urls)
            for key, item in value.items()
        }
        reference = rewritten.get("reference")
        if isinstance(reference, str):
            target = _reference_target(reference)
            if target in full_urls:
                rewritten["reference"] = full_urls[target]
        return rewritten
    if isinstance(value, list):
        return [_rewrite_references(item, full_urls) for item in value]
    return value


def create_transaction_bundle(collection_bundle: Bundle) -> Bundle:
    if not isinstance(collection_bundle, Bundle):
        raise TypeError("collection_bundle must be a Bundle")
    if collection_bundle.type != "collection":
        raise ValueError("collection_bundle must have type 'collection'")

    entries = collection_bundle.entry or []
    resource_data = [
        entry.resource.model_dump(mode="json", by_alias=True, exclude_none=True)
        for entry in entries
    ]

    full_urls: dict[tuple[str, str], str] = {}
    entry_full_urls: list[str] = []
    for resource in resource_data:
        full_url = f"urn:uuid:{uuid4()}"
        entry_full_urls.append(full_url)
        resource_id = resource.get("id")
        if isinstance(resource_id, str) and resource_id:
            full_urls[(resource["resourceType"], resource_id)] = full_url

    transaction_entries = []
    for resource, full_url in zip(resource_data, entry_full_urls):
        rewritten_resource = _rewrite_references(resource, full_urls)
        transaction_entries.append(
            {
                "fullUrl": full_url,
                "resource": rewritten_resource,
                "request": {
                    "method": "POST",
                    "url": rewritten_resource["resourceType"],
                },
            }
        )

    return Bundle.model_validate(
        {
            "resourceType": "Bundle",
            "type": "transaction",
            "entry": transaction_entries,
        }
    )
