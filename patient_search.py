"""
patient_search.py

Command-line FHIR application to search for Patient resources
and display results in a tabular format.

Demonstrates:
- Input → FHIR search → Bundle → rows
"""

import argparse
from typing import Dict

from fhir_client import (
    FHIR_BASE_URL,
    search,
    extract_resources,
    summarize_patient,
)


# ---------------------------------------------------------------------
# Table formatting helpers
# ---------------------------------------------------------------------

def print_table(rows, headers):
    """
    Print a simple fixed-width table without external dependencies.
    """
    col_widths = [len(h) for h in headers]

    for row in rows:
        for i, cell in enumerate(row):
            col_widths[i] = max(col_widths[i], len(str(cell)))

    def format_row(row):
        return "  ".join(str(cell).ljust(col_widths[i]) for i, cell in enumerate(row))

    print(format_row(headers))
    print("-" * (sum(col_widths) + 2 * (len(headers) - 1)))

    for row in rows:
        print(format_row(row))


# ---------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Search for Patients on a FHIR server"
    )
    parser.add_argument(
        "family",
        help="Patient family name (e.g., smith)"
    )
    parser.add_argument(
        "--gender",
        choices=["male", "female", "other", "unknown"],
        help="Filter by gender"
    )
    parser.add_argument(
        "--count",
        default="5",
        help="Maximum number of results to return (default: 5)"
    )

    args = parser.parse_args()

    # Build search parameters
    params: Dict[str, str] = {
        "family": args.family,
        "_count": args.count,
    }

    if args.gender:
        params["gender"] = args.gender

    print("\nPatient Search")
    print("=" * 64)
    print("Search criteria:")
    for k, v in params.items():
        if not k.startswith("_"):
            print(f"  {k:6} = {v}")
    print(f"  count  = {args.count}")

    print(f"\nFHIR Server: {FHIR_BASE_URL}\n")

    # Perform FHIR search
    bundle = search("Patient", **params)
    patients = extract_resources(bundle)

    if not patients:
        print("No patients found matching criteria.")
        return

    print(f"Returned {len(patients)} Patient resources\n")

    # Convert to table rows
    rows = []
    for patient in patients:
        summary = summarize_patient(patient)
        rows.append([
            summary["id"],
            summary["name"],
            summary["gender"],
            summary["birthDate"],
        ])

    headers = ["ID", "Name", "Gender", "Birth Date"]
    print_table(rows, headers)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\n✘ Patient search failed")
        print(f"Error: {exc}")

        

