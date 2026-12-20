# Load data (not included)

The models were trained on hourly national system load from NTDC for 2015–2020.
That data was shared privately and is **not** part of this repository.

To run the notebook with your own data, place a Parquet file here named
`PAK_ntdc.parquet` with two columns, in the format of `data/sample_load_format.csv`:

| Column | Type | Description |
|---|---|---|
| `Time (UTC)` | datetime | Start of the hour, in UTC |
| `Load (MW)` | float | System load in MW |

Or point the notebook at another file with the `NTDC_LOAD_FILE` environment variable.
