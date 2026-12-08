# Cricket analytics report

Open `cricket_dashboard.html` in a browser. It is a self-contained snapshot: it needs no credentials, web server or live Snowflake connection.

Its data comes from Snowflake reporting queries. The generated report displays the export date and loaded match scope. Search the batting and bowling tables to inspect a player. Source credit and metric definitions are included in the report.

To refresh it, run the pipeline, export the reporting results again and regenerate the report. SQL view definitions live in `sql_scripts/08_Analytics.sql`. The report is not an automatically updating or hosted dashboard.

Rebuild after downloading the single query result in `sql_scripts/10_ExportReport.sql` as CSV:

```text
python dashboard/build_report.py path/to/export.csv
```

The checked-in snapshot covers 10 matches from 12 to 21 October 2023. All 19 final quality checks passed. The other 23 locally available matches are not included.
