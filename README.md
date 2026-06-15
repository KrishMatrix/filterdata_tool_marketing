# CSV Event Attendance Comparator

A Python tool to compare event registration and attendance data using email addresses. Generates three filtered output files and prints a summary report.

---

## Problem It Solves

You have two CSV files after an event:
- `registered.csv` — everyone who signed up
- `participants.csv` — everyone who actually showed up

This tool cross-references them by email and tells you exactly who came, who didn't, and who showed up without registering.

---

## Project Structure

```
Filtering_the_data/
│
├── compare_csv.py               # Main script
├── registered.csv               # Input: registered attendees
├── participants.csv             # Input: actual participants
│
├── attended_registered.csv      # Output: registered AND attended
├── registered_not_attended.csv  # Output: registered but did NOT attend
└── attended_not_registered.csv  # Output: attended but NOT registered
```

---

## Requirements

- Python 3.7 or higher
- pandas library

Install pandas with:

```bash
pip install pandas
```

---

## How to Run

1. Place `compare_csv.py`, `registered.csv`, and `participants.csv` in the same folder.
2. Open a terminal in that folder.
3. Run:

```bash
python compare_csv.py
```

The three output CSV files will be created in the same folder automatically.

---

## Input File Format

Both CSV files must have an **email** column (any capitalisation is fine — the tool normalises it).

**registered.csv** — example:

| Name | Email | Phone | City |
|---|---|---|---|
| Alice Johnson | alice@example.com | 9876543210 | Mumbai |
| Bob Smith | bob@example.com | 9812345678 | Delhi |

**participants.csv** — example:

| Name | Email | Feedback |
|---|---|---|
| Alice Johnson | alice@example.com | Great event! |
| Zara Khan | zara@example.com | Amazing experience |

The two files do **not** need to have the same columns — only `email` is used for matching.

---

## Output Files

| File | Contains |
|---|---|
| `attended_registered.csv` | People who registered AND attended |
| `registered_not_attended.csv` | People who registered but did NOT attend |
| `attended_not_registered.csv` | People who attended but were NOT registered |

Each output file keeps all the original columns from its source file.

---

## Sample Summary Report

```
====================================================
  CSV Comparison Tool
====================================================

Loading 'registered.csv' ...
Loading 'participants.csv' ...
Saved -> attended_registered.csv
Saved -> registered_not_attended.csv
Saved -> attended_not_registered.csv

====================================================
  SUMMARY
====================================================
  Total registered                  : 8
  Total participants (attended)      : 6
  Registered AND attended            : 4
  Registered but did NOT attend      : 4
  Attended but were NOT registered   : 2
====================================================
```

---

## Data Cleaning Applied Automatically

| What is cleaned | How |
|---|---|
| Column name spaces | Stripped (`"  Email  "` → `"email"`) |
| Column name case | Lowercased (`"EMAIL"` → `"email"`) |
| Email spaces | Stripped (`" alice@example.com "` → `"alice@example.com"`) |
| Email case | Lowercased (`"ALICE@Example.COM"` → `"alice@example.com"`) |

This means messy, real-world CSV exports work without any manual cleanup.

---

## Error Handling

The script stops with a clear message if:

| Situation | Message shown |
|---|---|
| A CSV file does not exist | `[ERROR] File not found: filename.csv` |
| A CSV file is empty | `[ERROR] The file is empty: filename.csv` |
| No email column found | `[ERROR] No 'email' column found in: filename.csv` and lists detected columns |

---

## How the Matching Works

Email addresses from both files are loaded into Python **sets**, then compared using set operations:

```
registered AND attended     →  registered ∩ participants  (intersection)
registered NOT attended     →  registered − participants  (difference)
attended NOT registered     →  participants − registered  (difference)
```

Set operations are case-insensitive because all emails are lowercased before comparison.

---

## Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.7+ | Runtime |
| pandas | any recent | CSV reading, filtering, writing |
| os / sys | stdlib | File checks, clean exit on error |
