"""
bundle_inspect.py

Command-line tool to inspect FHIR Bundle responses and
understand pagination behavior.

Demonstrates:
- Bundle metadata
- link.self / link.next
- Paging through results
"""
import argparse
from typing import Dict, Optional
from urllib.parse import urlparse, parse_qs

import requests

from fhir_client import FHIR_BASE_URL, HEADERS, extract_resources


# ---------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------

def print_bundle_overview(bundle: Dict) -> None:
    print("\nBundle Overview")
    print("-" * 64)
    print(f"Bundle type:      {bundle.get('type')}")
    print(f"Total matches:   {bundle.get('total')}")
    print(f"Entries returned: {len(bundle.get('entry', []))}")


def print_bundle_links(bundle: Dict) -> Dict[str, str]:
    print("\nBundle Links:")
    links = {}
    for link in bundle.get("link", []):
        rel = link.get("relation")
        url = link.get("url")
        if rel and url:
            links[rel] = url
            print(f" - {rel}: {url}")
    return links


def print_entry_summary(bundle: Dict, page: int, start_index: int) -> int:
    print(f"\nEntry Summary (page {page})")
    print("-" * 64)

    entries = bundle.get("entry", [])
    for i, entry in enumerate(entries, start=start_index):
        resource = entry.get("resource", {})
        rtype = resource.get("resourceType", "Unknown")
        rid = resource.get("id", "unknown")
        print(f"{i}. {rtype}/{rid}")

    return start_index + len(entries)


def fetch_url(url: str) -> Dict:
    response = requests.get(
        url,
        headers=HEADERS,
        timeout=15,
    )
    if not response.ok:
        raise RuntimeError(f"HTTP {response.status_code}: {response.text}")
    return response.json()


# ---------------------------------------------------------------------
# Main application
# ---------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Inspect FHIR Bundle responses and pagination"
    )
    parser.add_argument(
        "query",
        help="FHIR search query (e.g., Patient?family=smith)"
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=1,
        help="Number of pages to retrieve (default: 1)"
    )

    args = parser.parse_args()

    print("\nFHIR Bundle Inspector")
    print("=" * 64)
    print(f"FHIR Server: {FHIR_BASE_URL}")
    print(f"Initial query: {args.query}")

    # Construct initial URL
    initial_url = f"{FHIR_BASE_URL.rstrip('/')}/{args.query.lstrip('/')}"

    page = 1
    index = 1
    url: Optional[str] = initial_url

    while url and page <= args.pages:
        bundle = fetch_url(url)

        if page == 1:
            print_bundle_overview(bundle)

        links = print_bundle_links(bundle)
        index = print_entry_summary(bundle, page, index)

        url = links.get("next")
        if url and page < args.pages:
            print("\nFetching next page...")

        page += 1

    print("\nDone.")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print("\n✘ Bundle inspection failed")
        print(f"Error: {exc}")
