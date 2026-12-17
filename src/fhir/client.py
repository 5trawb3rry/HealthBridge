from typing import Any
from urllib.parse import quote

import requests
from pydantic import BaseModel


FHIR_JSON = "application/fhir+json"


class FHIRClientError(Exception):
    """Raised when a FHIR server request cannot be completed."""


class FHIRClient:
    def __init__(self, base_url: str):
        if not isinstance(base_url, str) or not base_url.strip():
            raise ValueError("base_url must be a non-empty string")
        self.base_url = base_url.rstrip("/")

    def _serialize_resource(self, resource: Any) -> dict[str, Any]:
        if isinstance(resource, BaseModel):
            payload = resource.model_dump(
                mode="json", by_alias=True, exclude_none=True
            )
        elif isinstance(resource, dict):
            payload = resource
        else:
            raise TypeError("resource must be a dictionary or Pydantic model")

        if not isinstance(payload, dict):
            raise TypeError("resource must serialize to a dictionary")
        resource_type = payload.get("resourceType")
        if not isinstance(resource_type, str) or not resource_type:
            raise ValueError("resourceType must be a non-empty string")
        return payload

    def _post(self, url: str, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            response = requests.post(
                url,
                json=payload,
                headers={
                    "Content-Type": FHIR_JSON,
                    "Accept": FHIR_JSON,
                },
                timeout=30,
            )
            response.raise_for_status()
            response_data = response.json()
        except requests.exceptions.HTTPError as error:
            raise FHIRClientError(
                f"FHIR server returned HTTP error: {error}"
            ) from error
        except requests.exceptions.RequestException as error:
            raise FHIRClientError(f"Unable to reach FHIR server: {error}") from error
        except ValueError as error:
            raise FHIRClientError("FHIR server returned invalid JSON") from error

        if not isinstance(response_data, dict):
            raise FHIRClientError("FHIR server returned a non-object JSON response")
        return response_data

    def create_resource(self, resource: Any) -> dict[str, Any]:
        payload = self._serialize_resource(resource)
        resource_type = quote(payload["resourceType"], safe="")
        url = f"{self.base_url}/{resource_type}"
        return self._post(url, payload)

    def create_bundle(self, bundle: Any) -> dict[str, Any]:
        payload = self._serialize_resource(bundle)
        if payload["resourceType"] != "Bundle":
            raise ValueError("create_bundle requires a Bundle resource")
        return self._post(self.base_url, payload)

    def get_resource(self, resource_type: str, resource_id: str) -> dict[str, Any]:
        if not isinstance(resource_type, str) or not resource_type:
            raise ValueError("resource_type must be a non-empty string")
        if not isinstance(resource_id, str) or not resource_id:
            raise ValueError("resource_id must be a non-empty string")

        url = (
            f"{self.base_url}/{quote(resource_type, safe='')}/"
            f"{quote(resource_id, safe='')}"
        )
        try:
            response = requests.get(
                url,
                headers={"Accept": FHIR_JSON},
                timeout=30,
            )
            response.raise_for_status()
            response_data = response.json()
        except requests.exceptions.HTTPError as error:
            raise FHIRClientError(
                f"FHIR server returned HTTP error: {error}"
            ) from error
        except requests.exceptions.RequestException as error:
            raise FHIRClientError(f"Unable to reach FHIR server: {error}") from error
        except ValueError as error:
            raise FHIRClientError("FHIR server returned invalid JSON") from error

        if not isinstance(response_data, dict):
            raise FHIRClientError("FHIR server returned a non-object JSON response")
        return response_data