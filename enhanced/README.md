# Grazioso Salvare Rescue Dashboard — Enhanced Version

## Overview

This application displays animal shelter records and allows users to
identify potential rescue animals using predefined rescue profiles.

The enhanced version separates database access, application rules,
configuration, layout, and callbacks into individual modules. Automated
tests validate service behavior and dashboard helpers.

## Features

- Display all animal records or select a rescue profile.
- Filter records for water, mountain/wilderness, or disaster/tracking rescue.
- Filter and sort the animal table.
- Display breed counts in a chart.
- Display a selected animal's recorded coordinates on a map.
- Show helpful messages for empty results or invalid coordinates.
- Remove MongoDB identifiers from dashboard records.

Recorded coordinates describe outcome locations. They do not confirm an
animal's current location or suitability for rescue work.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Application entry point |
| `config.py` | Application configuration |
| `repository.py` | Database access |
| `service.py` | Rescue rules, record preparation, and coordinate validation |
| `layout.py` | Dashboard layout |
| `callbacks.py` | Dashboard interactions and visualization helpers |
| `test_dashboard.py` | Automated unit tests |
| `requirements.txt` | Python dependencies |
| `GraziosoSalvareLogo.png` | Dashboard logo |

The sibling `original` folder preserves the original project for comparison.

## Requirements

- Python 3.13, the version used for successful automated testing
- A running MongoDB server
- MongoDB Shell (`mongosh`)
- MongoDB Database Tools (`mongoimport`)
- The animal shelter outcomes CSV dataset

## Installation

From the `enhanced` directory, create a virtual environment:

```powershell
py -3.13 -m venv .venv313
.\.venv313\Scripts\python.exe -m pip install --upgrade pip
.\.venv313\Scripts\python.exe -m pip install -r .\requirements.txt
```

These commands use the virtual environment directly; activation is not
required.

## Dataset Import

The application uses the `aac` database and `animals` collection.

If MongoDB Database Tools is on PATH, import the CSV with:

```powershell
mongoimport --host 127.0.0.1 --port 27017 --db aac --collection animals --type csv --headerline --file "C:\path\to\aac_shelter_outcomes.csv"
```

Replace the file path with the actual CSV location. If `mongoimport` is
not on PATH, run it using its full executable path.

This example assumes a local MongoDB server without authentication.
An authenticated server requires appropriate import credentials.
The dashboard's read-only account cannot perform an import.

Import the dataset only once into an empty collection. Repeating the
import can create duplicate records.

The local dataset used during testing contained 10,000 records.

## Dashboard Configuration

Set the following environment variables in the PowerShell terminal used
to launch the application:

```powershell
$env:AAC_HOST = "127.0.0.1"
$env:AAC_AUTH_SOURCE = "aac"
$env:AAC_USERNAME = "aacuser"

$securePassword = Read-Host "Enter your local MongoDB password" -AsSecureString
$env:AAC_PASSWORD = [System.Net.NetworkCredential]::new("", $securePassword).Password
Remove-Variable securePassword
```

The configured MongoDB account must exist and have permission to read
the `aac` database. These variables apply to the current terminal and
processes launched from it.

Do not commit passwords to source control.

## Running the Dashboard

From the configured terminal:

```powershell
.\.venv313\Scripts\python.exe app.py
```

Open:

```text
http://127.0.0.1:8050
```

Press **Ctrl+C** in the application terminal to stop the server.

## Automated Testing

Run:

```powershell
.\.venv313\Scripts\python.exe -m unittest -v test_dashboard
```

All 19 tests passed in the Python 3.13 virtual environment.

The tests cover:

- Approved rescue-profile queries
- Invalid-profile rejection
- Independence of generated queries
- Record preparation and JSON conversion
- Numeric and invalid coordinate handling
- Service interactions with a mocked repository
- Empty results and simulated database failures
- Breed chart and map helpers

These tests do not connect to MongoDB or start the dashboard server.
They do not establish that live authentication or all browser
interactions work correctly.

## Manual Verification

Check the dashboard in a browser:

1. Confirm Reset / All Animals displays the imported records.
2. Select each rescue profile and check the table and count.
3. Filter the table and check that the breed chart updates.
4. Select an animal and check the map or coordinate warning.

Keep screenshots of these checks and the automated test summary as
supporting evidence.

## Environment Note

The date-conversion test triggered a pandas access violation in the
Python 3.15 environment. The same test suite passed in a clean Python
3.13 virtual environment. The exact cause of the earlier crash was not
established.

## Security and Limitations

The local MongoDB instance used during development had access control
disabled. Creating a database user does not enable authentication.

Keep this development instance restricted to the local computer.
Enable and verify MongoDB authentication before describing the setup
as secured or exposing it to other systems.

Rescue profiles identify candidates using recorded breed, sex, and age.
They do not replace professional assessment.

Do not include virtual environments, credentials, or Python cache
folders in the submitted source code.

## Algorithms and Data Structures Enhancement

The dashboard now includes a nearest-recorded-location search.
Users enter a latitude, longitude, radius in kilometers, and maximum
number of results.

The search checks all records matching the selected rescue profile,
not just the displayed table page. It skips invalid coordinates and
uses the Haversine formula to calculate geographic distances.

A bounded max-heap keeps only the requested number of nearest results.
The farthest retained result is replaced when a closer record is found.
Selected records are then displayed in nearest-first order.

MongoDB document identifiers break equal-distance ties. These
identifiers are removed before records are displayed.

### Validation and Limitations

Search settings are validated before requesting database records.
The result limit must be a whole number from 1 to 500.

Distances use recorded outcome coordinates. They do not represent
driving distances, verified current locations, availability, or
rescue suitability.

Both search methods must examine every candidate. Streaming database
records avoids creating a full candidate list for the nearest search,
but database retrieval can still affect response time.

### Testing

Run all automated tests:

```powershell
.\.venv313\Scripts\python.exe -m unittest -v test_dashboard test_nearest test_repository test_nearest_service

## Database Enhancement

The dashboard now uses MongoDB-backed pagination and sorting in the
normal rescue-profile view. Only the requested table page is returned
to the browser.

Page numbers, page sizes, sort fields, and sort directions are validated.
Page sizes are limited to 1–100 records. The unique MongoDB document
identifier is added as a sorting tie-breaker and removed before display.

MongoDB counts all matching records and aggregates breed counts across
the full rescue profile. The chart therefore represents all matching
records rather than only the displayed page.

Free-text column filtering is disabled to avoid misleading page-only
filtering. Approved rescue-profile filters remain available.

Nearest-location searching uses a separate streaming candidate path.
It continues to evaluate all matching candidates, independently of
table pagination. Its chart summarizes the bounded nearest results.

### Database Security

MongoDB authorization is enabled, and the local server is bound to
127.0.0.1.

The dashboard account has the read role on the aac database.
Index creation uses a separate account with a collection-specific
custom role granting createIndex and listIndexes on aac.animals.

User administration uses a separate administrative account. Neither
administrative nor index-setup credentials belong in dashboard
configuration or source files.

Database passwords are supplied outside source code. Setup scripts
prompt privately for passwords and do not save them in project files.

### Index Evaluation

Two indexes were evaluated:

- dashboard_animal_id_stable:
  animal_id ascending, followed by _id ascending.
- dashboard_rescue_filter:
  animal_type, sex_upon_outcome, breed, and
  age_upon_outcome_in_weeks, all ascending.

The comparison reused the baseline filters, sorts, offsets, and limits.
Matching totals and returned-record counts remained unchanged.

| Query | Documents Before | Documents After | Keys After |
|---|---:|---:|---:|
| All Animals, first page | 10000 | 6 | 6 |
| All Animals, last page | 10000 | 4 | 10000 |
| Water Rescue, first page | 10000 | 17 | 21 |
| Water Rescue, last page | 10000 | 17 | 21 |
| Mountain Rescue, first page | 10000 | 5 | 12 |
| Disaster Rescue, first page | 10000 | 4 | 10 |

All Animals queries used the stable-sort index without an explicit
SORT stage. Rescue-profile queries used the rescue-filter index but
still required sorting of their smaller matching datasets.

These measurements demonstrate reduced document scanning for the
selected table queries. They do not measure end-to-end dashboard
latency or the performance of count and aggregation operations.
Authorization was also enabled between the two reports.

Explain execution times are diagnostic single-run measurements, not
a repeated timing benchmark. A reported time of zero milliseconds
does not mean that an operation is instantaneous.

### Limitations

Offset-based pagination still requires traversing earlier results.
The last All Animals page examined 10000 index keys despite fetching
only four documents.

The indexes do not optimize every supported user-selected sort.
Indexes also consume storage and add maintenance overhead for writes.

Counting, page retrieval, and breed aggregation are separate operations,
not an atomic snapshot. Concurrent database changes can temporarily
produce differences between their results.

### Tests and Evidence

Run the automated tests:

    .\.venv313\Scripts\python.exe -m unittest -v test_dashboard test_nearest test_repository test_nearest_service test_database_queries test_database_service

The automated suite passed 70 tests. Manual browser checks passed for
paging, sorting, rescue-profile changes, chart totals, row selection,
nearest searching, and clearing the search.

Index evidence is saved in:

- database_baseline.json
- database_after_indexes.json

Index creation is a separate authorized setup operation:

    .\.venv313\Scripts\python.exe setup_database_indexes.py

The baseline and comparison scripts preserve existing report files
rather than overwrite them.