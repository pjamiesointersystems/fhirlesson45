"""
patient_summary.py

Command-line FHIR application that summarizes a patient
across multiple related FHIR resources.

Demonstrates:
- Cross-resource queries
- _summary=count
- Aggregation and data shaping
"""


import argparse
from typing import Dict, Optional

from fhir_client import (
    get_resource,
    search,
    extract_resources,
    human_name,
)


# ---------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------

def count_resources(resource_type: str, patient_id: str) -> int:
    """
    Use _summary=count to count resources related to a patient.
    """
    bundle = search(
        resource_type,
        subject=f"Patient/{patient_id}",
        _summary="count",
    )
    return bundle.get("total", 0)


def latest_last_updated(resource_type: str, patient_id: str) -> Optional[str]:
    """
    Retrieve the most recent meta.lastUpdated timestamp
    for a given resource type.
    """
    bundle = search(
        resource_type,
        subject=f"Patient/{patient_id}",
        _count="1",
        _sort="-_lastUpdated",
    )

    resources = extract_resources(bundle)
    if not resources:
        return None

    meta = resources[0].get("meta", {})
    return meta.get("lastUpdated")


# ---------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Summarize a patient across multiple FHIR resources"
    )
    parser.add_argument(
        "patient_id",
        help="FHIR Patient ID"
    )

    args = parser.parse_args()

    print("\nPatient Summary")
    print("=" * 64)

    # --- Core patient info ------------------------------------------

    patient = get_resource("Patient", args.patient_id)

    print(f"Patient:   {human_name(patient)}")
    print(f"Gender:    {patient.get('gender', 'unknown')}")
    print(f"Birthdate: {patient.get('birthDate', 'unknown')}")
    print(f"Active:    {patient.get('active', 'unknown')}")

    # --- Resource counts --------------------------------------------

    print("\nFHIR Resource Counts")
    print("-" * 64)

    resource_types = [
        "Observation",
        "Encounter",
        "Condition",
        "MedicationRequest",
    ]

    counts: Dict[str, int] = {}

    for rtype in resource_types:
        try:
            counts[rtype] = count_resources(rtype, args.patient_id)
            print(f"{rtype + ':':20} {counts[rtype]}")
        except Exception:
            counts[rtype] = 0
            print(f"{rtype + ':':20} unavailable")

    # --- Last updated timestamps ------------------------------------

    print("\nLast Updated")
    print("-" * 64)

    patient_updated = patient.get("meta", {}).get("lastUpdated")
    if patient_updated:
        print(f"{'Patient:':15} {patient_updated}")

    for rtype in resource_types:
        updated = latest_last_updated(rtype, args.patient_id)
        if updated:
            print(f"{rtype + ':':15} {updated}")

    print("\nSummary complete.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\n✘ Failed to generate patient summary")
        print(f"Error: {exc}")