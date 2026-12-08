# Cricket analytics report

Open `cricket_dashboard.html` in a browser to explore the 10 verified matches. The report uses a saved Snowflake export and runs locally without credentials.

To refresh it, run the query in [10_ExportReport.sql](../sql_scripts/10_ExportReport.sql), download the result as CSV, then run this from the repository root:

```sh
python dashboard/build_report.py path/to/export.csv
```

The builder uses Python's standard library. The checked-in [export.csv](export.csv) can also be used by running the builder without an argument. See [metric definitions](../documentation/METRICS.md) and [data attribution](../NOTICE.md).