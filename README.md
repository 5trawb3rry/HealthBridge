# HealthBridge

HealthBridge is a learning project that converts HL7 v2 messages into FHIR R4
models and exposes parsing, conversion, and validation through FastAPI.

## Architecture

```text
HL7 v2 message
  -> src/hl7/parser.py
  -> src/converters/message_mapper.py
  -> collection Bundle
  -> src/fhir/resources/bundle.py:create_transaction_bundle()
  -> transaction Bundle
  -> src/fhir/client.py
  -> FHIR R4 server
```

The PID, PV1, and OBX segment mappers are independent:

- `src/converters/patient_mapper.py`
- `src/converters/encounter_mapper.py`
- `src/converters/observation_mapper.py`

FHIR resource models live under `src/fhir/models/` and reusable data types live
in `src/fhir/resources/common.py`.

## Setup

Create and activate a virtual environment, then install dependencies:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Run the test suite:

```powershell
python -m pytest
```

Start the API:

```powershell
python -m uvicorn src.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

## API endpoints

### POST `/hl7/parse`

Accepts a structured JSON request containing an HL7 message:

```json
{
  "message": "MSH|^~\\&|HOSPITAL|SYSTEM|LAB|SYSTEM|202612141200||ADT^A01|12345|P|2.5\nPID|1||123456^^^HOSPITAL||DOE^JOHN||19900101|M"
}
```

Returns the parser's structured segment output.

### POST `/hl7/convert`

Uses the same request shape as `/hl7/parse` and returns a collection Bundle
containing mapped Patient, Encounter, and Observation resources.

### POST `/fhir/validate`

Accepts a FHIR resource dictionary and returns:

```json
{
  "valid": true,
  "errors": [],
  "resource": {}
}
```

## FHIR REST client

`FHIRClient` uses `application/fhir+json`:

```python
from src.fhir.client import FHIRClient

client = FHIRClient("https://hapi.fhir.org/baseR4")
response = client.create_resource(
    {
        "resourceType": "Patient",
        "gender": "male",
        "birthDate": "1990-05-21",
    }
)
```

Use `create_bundle()` for a transaction Bundle and `get_resource()` to retrieve
a resource by type and ID.

## Transaction conversion

Collection Bundles are used for local transformation. Convert them to transaction
Bundles before submitting multiple resources:

```python
from src.fhir.resources.bundle import create_transaction_bundle

transaction = create_transaction_bundle(collection_bundle)
response = client.create_bundle(transaction)
```

Each transaction entry receives a unique `urn:uuid:` `fullUrl`, a `POST`
request, and the original resource data. Relative references to resources
inside the collection are rewritten to the matching `fullUrl`.