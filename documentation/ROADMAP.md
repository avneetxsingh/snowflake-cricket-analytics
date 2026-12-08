# Project scope

This repository implements the small Snowflake-only version: internal staging, raw ingestion, clean transformations, dimensions/facts, quality checks, a pipeline procedure, an optional task and reporting views.

Execution results and remaining limitations belong in `VALIDATION.md`.

Possible future extensions, outside this version:

- Automate source acquisition and event notifications using external storage and Snowpipe.
- Replace full refresh with match-level incremental publication when data volume warrants it.
- Add atomic reporting publication and concurrency controls for production use.
- Resolve historical player/venue aliases and broaden the test dataset.
- Add official scorecard reconciliation and batter dismissal-based averages.

These are extensions, not implemented features.
