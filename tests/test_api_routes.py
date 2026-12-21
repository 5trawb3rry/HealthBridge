from src.api.routes import (
    HL7MessageRequest,
    convert_hl7_message,
    parse_hl7_message,
    validate_fhir_resource,
)
from src.main import app


HL7_MESSAGE = (
    "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||"
    "ADT^A01|12345|P|2.5\n"
    "PID|1||123456^^^HOSPITAL||DOE^JOHN||19900101|M\n"
    "PV1|1|I|WARD^101^A\n"
    "OBX|1|NM|GLU^Glucose||95|mg/dL|||N||F"
)


def test_root_redirects_to_swagger_docs():
    route = next(
        route
        for route in app.routes
        if getattr(route, "path", None) == "/"
    )

    response = route.endpoint()

    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


def test_parse_hl7_endpoint():
    response = parse_hl7_message(HL7MessageRequest(message=HL7_MESSAGE))

    assert response["message_type"] == "ADT"
    assert response["segments"][1]["segment"] == "PID"


def test_convert_hl7_endpoint():
    response = convert_hl7_message(HL7MessageRequest(message=HL7_MESSAGE))

    bundle = response
    assert bundle["resourceType"] == "Bundle"
    assert bundle["type"] == "collection"
    assert [entry["resource"]["resourceType"] for entry in bundle["entry"]] == [
        "Patient",
        "Encounter",
        "Observation",
    ]


def test_validate_fhir_endpoint():
    response = validate_fhir_resource(
        {
            "resourceType": "Patient",
            "gender": "male",
            "birthDate": "1990-05-21",
        }
    )

    assert response["valid"] is True
    assert response["resource"]["resourceType"] == "Patient"


def test_validate_fhir_endpoint_reports_invalid_resource():
    response = validate_fhir_resource(
        {"resourceType": "Patient", "gender": "invalid"}
    )

    assert response["valid"] is False
    assert response["resource"] is None
