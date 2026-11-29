# Dataset preparation

Source: [Cricsheet](https://cricsheet.org/downloads/).

Initial scope: men's One Day International matches in JSON format.

1. On the downloads page, find **By Match Type → One-day internationals → Men → JSON**.
2. Download and extract the archive locally under this folder.
3. Select 10 match JSON files for development. Keep them in a local `sample/` subfolder if useful.
4. Open one file and identify the `meta`, `info` and `innings` sections.
5. Record the selected filenames, download date, format versions and revisions in project notes before loading.

The actual files and archives are ignored by Git. Dataset licensing and attribution must be reviewed before adding any data sample to the public repository.

## What to inspect

- `meta`: format version, creation date and revision.
- `info`: dates, teams, player registry, venue, officials, toss and outcome.
- `innings`: innings arrays containing overs and delivery events.
- Optional or missing fields and matches with incomplete play.

Match identity will be derived from the source filename's match identifier, excluding directories and compression extensions. It will not depend exclusively on `match_type_number`.

Dataset preparation is pending. No downloaded dataset is included in this repository.
