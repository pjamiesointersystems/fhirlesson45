"""
fhir_test_client.py

Simple executable tests for fhir_client.py.

These are *not* unit tests — they are instructional,
integration-style tests meant to:

- verify connectivity
- demonstrate FHIR behaviors
- explore real server responses
"""

from pprint import pprint

from fhir_client import (
    FHIR_BASE_URL,
    get_resource,
    search,
    extract_resources,
    human_name,
)


# ---------------------------------------------------------------------
# Test runner helpers
# ---------------------------------------------------------------------

def run_test(title: str, fn):
    print("\n" + "=" * 72)
    print(title)
    print("=" * 72)
    try:
        fn()
        print("\n✔ Test completed successfully")
    except Exception as exc:
        print("\n✘ Test failed")
        print(f"  Error: {exc}")


# ---------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------

def test_server_metadata():
    """
    Verify that the FHIR server is reachable by reading /metadata.
    """
    print(f"FHIR base URL: {FHIR_BASE_URL}")
    metadata = get_resource("metadata", "")

    print("\nFHIR Version:", metadata.get("fhirVersion"))
    software = metadata.get("software", {})
    print("Software:", software.get("name"), software.get("version"))

    resources = metadata.get("rest", [])[0].get("resource", [])
    resource_types = [r.get("type") for r in resources if "type" in r]

    print("\nSupported resource types (sample):")
    for r in resource_types[:10]:
        print(" -", r)


def test_patient_search():
    """
    Search for patients and list a few results.
    """
    print("Searching for Patients (no filters, _count=5)...")
    bundle = search("Patient", _count="5")

    patients = extract_resources(bundle)
    print(f"Returned {len(patients)} Patient resources")

    for p in patients:
        print(f" - {p.get('id'):10} {human_name(p)}")


def test_patient_read_round_trip():
    """
    Read a patient by ID retrieved from a search.
    """
    print("Finding a Patient ID via search...")
    bundle = search("Patient", _count="1")
    patients = extract_resources(bundle)

    if not patients:
        print("No patients found — cannot run test")
        return

    patient_id = patients[0]["id"]
    print("Using Patient ID:", patient_id)

    patient = get_resource("Patient", patient_id)

    print("\nPatient resource:")
    print("ID:", patient.get("id"))
    print("Name:", human_name(patient))
    print("Gender:", patient.get("gender"))
    print("Birth date:", patient.get("birthDate"))


def test_bundle_structure():
    """
    Examine Bundle-level metadata.
    """
    print("Inspecting Bundle metadata for Patient search...")
    bundle = search("Patient", _count="3")

    print("Bundle type:", bundle.get("type"))
    print("Total (if present):", bundle.get("total"))
    print("Number of entries:", len(bundle.get("entry", [])))

    print("\nBundle links:")
    for link in bundle.get("link", []):
        print(f" - {link.get('relation')}: {link.get('url')}")


def test_observations_for_patient():
    """
    Demonstrate a cross-resource query.
    """
    print("Locating a Patient to test Observations...")
    bundle = search("Patient", _count="1")
    patients = extract_resources(bundle)

    if not patients:
        print("No patients found — cannot run test")
        return

    patient_id = patients[0]["id"]
    print("Patient ID:", patient_id)

    print("\nSearching for Observations for this patient...")
    obs_bundle = search(
        "Observation",
        subject=f"Patient/{patient_id}",
        _count="10",
    )

    observations = extract_resources(obs_bundle)
    print(f"Found {len(observations)} Observation resources")

    for obs in observations[:5]:
        code = obs.get("code", {}).get("text", "unknown")
        status = obs.get("status")
        print(f" - {obs.get('id'):10} {code} ({status})")


def test_operation_outcome_handling():
    """
    Intentionally trigger an error to show OperationOutcome handling.
    """
    print("Attempting to read a non-existent Patient...")
    try:
        get_resource("Patient", "THIS-ID-DOES-NOT-EXIST")
    except Exception as exc:
        print("\nCaught expected error:")
        print(exc)


# ---------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------

if __name__ == "__main__":
    print("\nFHIR Client Integration Tests")
    print("=" * 72)

    run_test("1. Server metadata (/metadata)", test_server_metadata)
    run_test("2. Patient search", test_patient_search)
    run_test("3. Patient read round-trip", test_patient_read_round_trip)
    run_test("4. Bundle structure inspection", test_bundle_structure)
    run_test("5. Observations for a patient", test_observations_for_patient)
    run_test("6. OperationOutcome error handling", test_operation_outcome_handling)

    print("\nAll tests complete.")
