# Source data

Download JSON match data from [Cricsheet](https://cricsheet.org/downloads/). The project was checked against a local 33-match 2023 World Cup sample, identified in `documentation/dataset_manifest.csv`.

Keep archives and extracted JSON in this local folder. They are ignored by Git. Only select numeric match files such as `1384401.json`. Files beginning with `._` and folders named `__MACOSX` are macOS metadata, not JSON cricket records.

Each actual match file contains `meta`, `info` and `innings`. Keep those source documents unchanged. Upload them into `CRICKET_DB.LAND.MY_STG` after scripts 00 and 01. For a corrected match, use a new stage subfolder and retain the numeric match filename.

To reproduce the exact analysis, obtain the match IDs and revisions in the manifest. The public Cricsheet archive can change, so a later download may contain revisions or a different selection. No complete-tournament coverage is implied.

Data source: Cricsheet. JSON data is subject to the [Open Data Commons Attribution License 1.0](https://opendatacommons.org/licenses/by/1-0/). See [Cricsheet licensing](https://cricsheet.org/licensing/).
