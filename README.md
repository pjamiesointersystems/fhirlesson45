# Constructing Simple FHIR Applications (Python + CLI)

This repository contains the VS Code-ready starter code for the lesson **“Constructing Simple FHIR Applications”**. The lesson theme is intentionally minimal: **no UI, no SMART on FHIR, no OAuth**—just **Python + HTTP + useful, human-readable output**. :contentReference[oaicite:0]{index=0}

Every program follows the same core design pattern:

**CLI args → FHIR REST call → FHIR Bundle/Resource → Python data shaping → Human-readable output** :contentReference[oaicite:1]{index=1}

---

## Prerequisites

### 1) A working local FHIR server (Docker or Podman)
These demos are designed to run against **your local IRIS for Health FHIR repository**. :contentReference[oaicite:2]{index=2}  
Before running any scripts, make sure your **FHIR repository container is up and healthy** under **Docker or Podman** on your local machine.

A quick sanity check is to confirm that `GET /metadata` responds with a **CapabilityStatement** (that’s exactly what the first demo app does). :contentReference[oaicite:3]{index=3}

### 2) Python environment
You’ll need a working Python 3 environment plus common HTTP tooling (these scripts assume a simple “plain Python + requests” approach). :contentReference[oaicite:4]{index=4}

---

## What’s in this repo

### Shared helper module
- **`fhir_client.py`** — shared helper module used by all demos. It centralizes base URL, headers, authentication, and error handling so the lesson can focus on *FHIR behavior and data shaping* rather than plumbing. :contentReference[oaicite:5]{index=5} :contentReference[oaicite:6]{index=6}

---

## The 5 demo programs

Each demo is small, runnable, and intended to demonstrate a specific FHIR concept while producing **human-readable output**. :contentReference[oaicite:7]{index=7}

### 1) `fhir_ping.py` — “Is this server alive?”
**Goal:** Prove the server is reachable and actually speaks FHIR.  
**FHIR concept:** `GET /metadata` returns a **CapabilityStatement** (think of it as the server’s “contract”). :contentReference[oaicite:8]{index=8}  
Run this first—if it fails, nothing else will work.

**Example:**
```bash
python fhir_ping.py


### patient_search.py — Patient search + data shaping

Goal: Perform a Patient search and shape results into readable rows/tables.
FHIR concepts:

Search vs read

Query parameters

Search always returns a Bundle (even if there’s only one match) 


Python concepts:

argparse for CLI input

Defensive access for optional fields

Turning hierarchical FHIR JSON into “rows” 


Example:

python patient_search.py smith --count 5

### patient_show.py — Read one Patient and present it for humans

Goal: Retrieve one Patient by id and print a clean, human-friendly summary.
FHIR concepts:

GET /Patient/{id}

Optional fields are everywhere (raw FHIR ≠ user-friendly) 

Python concepts:

Safe dictionary access

Separation of retrieval vs presentation

Extract-style helpers for shaping nested structures 

Example:

python patient_show.py <patient_id>

### patient_summary.py — Summarize a patient “as a patient,” not just a resource

Goal: Pull together a one-screen “patient overview” by coordinating multiple FHIR queries.
FHIR concepts:

Cross-resource queries and references (e.g., Observation.subject)

Using _summary=count to get counts efficiently 




Python concepts:

Aggregation across multiple API calls

Reuse of helper functions

Graceful handling of missing data 

FHIR Application Development

Example:

python patient_summary.py <patient_id>

bundle_inspect.py — Inspect, debug, and page through Bundles

Goal: Make Bundles understandable and debuggable—especially pagination.
FHIR concepts (critical):

Bundle type (e.g., searchset)

total vs returned entry

Pagination links: link.self, link.next, link.prev

_count is page size, not “limit” 

Python concepts:

Iterative paging

URL-following (don’t guess next-page URLs)

Defensive inspection with debug-friendly output 

FHIR Application Development

Example:

python bundle_inspect.py "Patient?_count=3"


###  Recommended workflow (do this in order)

Start your FHIR repository container (Docker/Podman) and confirm it’s running.

Run fhir_ping.py to verify /metadata works. 

Use patient_search.py to find a patient and get an id. 

Use patient_show.py to read + display a single Patient.

Use patient_summary.py to build cross-resource context.

Use bundle_inspect.py whenever results look “weird” (paging and Bundle metadata usually explain it). 
