import json
import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
if __package__ in (None, ""):
    sys.path.insert(0, str(_PROJECT_ROOT))

from src.fhir.models.patient import Patient


_PATIENT_PATH = _PROJECT_ROOT / "data" / "fhir_resources" / "patient.json"
_ALLOWED_GENDERS = {"male", "female", "other", "unknown"}


def validate_patient_resource(patient):
    if not isinstance(patient, dict):
        raise TypeError("Patient resource must be a JSON object")

    resource_type = patient.get("resourceType")
    if not isinstance(resource_type, str):
        raise TypeError("resourceType must be a string")
    if resource_type != "Patient":
        raise ValueError("The resource is not a Patient resource")

    if "id" in patient and not isinstance(patient["id"], str):
        raise TypeError("id must be a string")

    names = patient.get("name", [])
    if not isinstance(names, list):
        raise TypeError("name must be a list")
    for index, name in enumerate(names):
        if not isinstance(name, dict):
            raise TypeError(f"name[{index}] must be an object")
        if "use" in name and not isinstance(name["use"], str):
            raise TypeError(f"name[{index}].use must be a string")
        if "given" in name and (
            not isinstance(name["given"], list)
            or not all(isinstance(value, str) for value in name["given"])
        ):
            raise TypeError(f"name[{index}].given must be a list of strings")
        if "family" in name and not isinstance(name["family"], str):
            raise TypeError(f"name[{index}].family must be a string")
        if "text" in name and not isinstance(name["text"], str):
            raise TypeError(f"name[{index}].text must be a string")

    if "gender" in patient:
        gender = patient["gender"]
        if not isinstance(gender, str):
            raise TypeError("gender must be a string")
        if gender not in _ALLOWED_GENDERS:
            raise ValueError(
                "gender must be one of: male, female, other, unknown"
            )

    if "birthDate" in patient and not isinstance(patient["birthDate"], str):
        raise TypeError("birthDate must be a string")

    return patient


def load_patient_resource():
    if not _PATIENT_PATH.is_file():
        raise FileNotFoundError(f"Patient JSON not found: {_PATIENT_PATH}")

    with _PATIENT_PATH.open(encoding="utf-8") as file:
        return validate_patient_resource(json.load(file))


def display_patient_resource(patient):
    print("Resource type:", patient["resourceType"])
    print("Patient names:")

    names = patient.get("name", [])
    if not names:
        print("  Not provided")
    for name in names:
        use = name.get("use", "unspecified") or "unspecified"
        name_text = name.get("text")
        if not name_text:
            name_parts = name.get("given", [])
            family = name.get("family")
            if family:
                name_parts = name_parts + [family]
            name_text = " ".join(name_parts) or "Name details not provided"
        print(f"  {use}: {name_text}")

    print("Patient gender:", patient.get("gender", "Not provided"))
    print("Patient birth date:", patient.get("birthDate", "Not provided"))


def main():
    patient_json = load_patient_resource()
    patient = Patient.model_validate(patient_json)

    # Convert Pydantic object back into a Python dictionary
    patient_dict = patient.model_dump()

    # Convert Pydantic object into a JSON string
    patient_json_string = patient.model_dump_json()


    print("\n new stuff added balaablsbdlasb'ib'p")


    print(patient_dict)
    print(patient_json_string)
    display_patient_resource(patient_json)


if __name__ == "__main__":
    main()
