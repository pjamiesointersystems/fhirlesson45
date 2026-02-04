"""
patient_show.py

Command-line FHIR application to retrieve and display
a single Patient resource in a human-friendly format.

Demonstrates:
- GET /Patient/{id}
- Data shaping
"""


import argparse
from typing import Dict, List

from fhir_client import get_resource, human_name


# ---------------------------------------------------------------------
# Data shaping helpers
# ---------------------------------------------------------------------

def extract_identifiers(patient: Dict) -> List[str]:
    identifiers = patient.get("identifier", [])
    results = []

    for ident in identifiers:
        system = ident.get("system", "")
        value = ident.get("value", "")

        label = "Identifier"
        if "MRN" in system.upper():
            label = "MRN"

        if value:
            results.append(f"{label}: {value}")

    return results


def extract_telecom(patient: Dict) -> List[str]:
    telecoms = patient.get("telecom", [])
    results = []

    for t in telecoms:
        system = t.get("system", "")
        value = t.get("value", "")
        if system and value:
            results.append(f"{system}: {value}")

    return results


def extract_address(patient: Dict) -> List[str]:
    addresses = patient.get("address", [])
    if not addresses:
        return []

    addr = addresses[0]  # show first address only
    lines = []

    for line in addr.get("line", []):
        lines.append(line)

    city = addr.get("city", "")
    state = addr.get("state", "")
    postal = addr.get("postalCode", "")
    country = addr.get("country", "")

    city_line = ", ".join(p for p in [city, state, postal] if p)
    if city_line:
        lines.append(city_line)

    if country:
        lines.append(country)

    return lines


# ---------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Display a Patient resource in a readable format"
    )
    parser.add_argument(
        "patient_id",
        help="FHIR Patient ID"
    )

    args = parser.parse_args()

    print("\nPatient Details")
    print("=" * 64)

    patient = get_resource("Patient", args.patient_id)

    # --- Core demographics ------------------------------------------

    print(f"ID:        {patient.get('id', '')}")
    print(f"Name:      {human_name(patient)}")
    print(f"Gender:    {patient.get('gender', 'unknown')}")
    print(f"Birthdate: {patient.get('birthDate', 'unknown')}")
    print(f"Active:    {patient.get('active', 'unknown')}")

    # --- Identifiers ------------------------------------------------

    identifiers = extract_identifiers(patient)
    if identifiers:
        print("\nIdentifiers:")
        for ident in identifiers:
            print(f"  - {ident}")

    # --- Telecom ----------------------------------------------------

    telecoms = extract_telecom(patient)
    if telecoms:
        print("\nTelecom:")
        for t in telecoms:
            print(f"  - {t}")

    # --- Address ----------------------------------------------------

    address_lines = extract_address(patient)
    if address_lines:
        print("\nAddress:")
        for line in address_lines:
            print(f"  {line}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\n✘ Failed to retrieve patient")
        print(f"Error: {exc}")


