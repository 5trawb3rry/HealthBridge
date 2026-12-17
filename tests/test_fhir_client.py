import pytest
import requests

from src.fhir.client import FHIRClient, FHIRClientError


class MockResponse:
    def __init__(self, payload=None, error=None, json_error=None):
        self.payload = payload
        self.error = error
        self.json_error = json_error

    def raise_for_status(self):
        if self.error is not None:
            raise self.error

    def json(self):
        if self.json_error is not None:
            raise self.json_error
        return self.payload


def test_create_resource_posts_fhir_json(monkeypatch):
    captured = {}

    def mock_post(url, **kwargs):
        captured["url"] = url
        captured["kwargs"] = kwargs
        return MockResponse({"resourceType": "Patient", "id": "patient-001"})

    monkeypatch.setattr(requests, "post", mock_post)

    result = FHIRClient("https://hapi.fhir.org/baseR4").create_resource(
        {"resourceType": "Patient", "id": "patient-001"}
    )

    assert result["id"] == "patient-001"
    assert captured["url"] == "https://hapi.fhir.org/baseR4/Patient"
    assert captured["kwargs"]["headers"]["Content-Type"] == "application/fhir+json"
    assert captured["kwargs"]["headers"]["Accept"] == "application/fhir+json"


def test_create_bundle_posts_to_base_url(monkeypatch):
    captured = {}

    def mock_post(url, **kwargs):
        captured["url"] = url
        captured["kwargs"] = kwargs
        return MockResponse({"resourceType": "Bundle", "type": "collection"})

    monkeypatch.setattr(requests, "post", mock_post)

    result = FHIRClient("https://hapi.fhir.org/baseR4").create_bundle(
        {"resourceType": "Bundle", "type": "collection"}
    )

    assert result["resourceType"] == "Bundle"
    assert captured["url"] == "https://hapi.fhir.org/baseR4"
    assert captured["kwargs"]["json"]["type"] == "collection"


def test_get_resource_requests_type_and_id(monkeypatch):
    captured = {}

    def mock_get(url, **kwargs):
        captured["url"] = url
        captured["kwargs"] = kwargs
        return MockResponse({"resourceType": "Patient", "id": "patient-001"})

    monkeypatch.setattr(requests, "get", mock_get)

    result = FHIRClient("https://hapi.fhir.org/baseR4").get_resource(
        "Patient", "patient-001"
    )

    assert result["id"] == "patient-001"
    assert captured["url"] == "https://hapi.fhir.org/baseR4/Patient/patient-001"
    assert captured["kwargs"]["headers"]["Accept"] == "application/fhir+json"


def test_get_resource_url_encodes_resource_type_and_id(monkeypatch):
    captured = {}

    def mock_get(url, **kwargs):
        captured["url"] = url
        return MockResponse({"resourceType": "Patient", "id": "id with/slash"})

    monkeypatch.setattr(requests, "get", mock_get)

    FHIRClient("https://hapi.fhir.org/baseR4").get_resource(
        "Patient Type", "id with/slash"
    )

    assert captured["url"] == (
        "https://hapi.fhir.org/baseR4/Patient%20Type/id%20with%2Fslash"
    )


@pytest.mark.parametrize(
    ("request_error", "message"),
    [
        (requests.exceptions.ConnectionError("offline"), "Unable to reach"),
        (
            requests.exceptions.HTTPError("404"),
            "HTTP error",
        ),
    ],
)
def test_client_wraps_connection_and_http_errors(monkeypatch, request_error, message):
    def mock_get(*args, **kwargs):
        if isinstance(request_error, requests.exceptions.HTTPError):
            return MockResponse(error=request_error)
        raise request_error

    monkeypatch.setattr(requests, "get", mock_get)

    with pytest.raises(FHIRClientError, match=message):
        FHIRClient("https://hapi.fhir.org/baseR4").get_resource(
            "Patient", "missing"
        )


def test_client_rejects_invalid_json(monkeypatch):
    def mock_get(*args, **kwargs):
        return MockResponse(json_error=ValueError("bad json"))

    monkeypatch.setattr(requests, "get", mock_get)

    with pytest.raises(FHIRClientError, match="invalid JSON"):
        FHIRClient("https://hapi.fhir.org/baseR4").get_resource(
            "Patient", "patient-001"
        )
