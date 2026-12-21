# `telecom/` — place the course dataset here (not tracked)

The two CSV files are proprietary GCI World 2026 course data and are **not included** in this repository
(`.gitignore` excludes everything in this folder except this file).

Expected local layout:

```text
telecom/
├── Client.csv    # customer attributes (100,000 rows x 50 columns)
├── Record.csv    # usage / billing / outcome columns (100,000 rows x 51 columns)
└── README.md     # this file (tracked)
```

Both files carry the key `Customer_ID` and join one-to-one (verified in `analysis/01_data_audit.ipynb`).
Obtain the files from the GCI World 2026 course materials (Omnicampus) under the course's terms of use.
See the top-level [README](../README.md#data-and-governance) for the high-level schema.
