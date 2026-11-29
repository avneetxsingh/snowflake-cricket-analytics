# Architecture and design decisions

Status: proposed design; implementation and validation are pending.

## Layers

| Schema | Responsibility |
| --- | --- |
| LAND | Internal stage and JSON file format for initial file ingestion |
| RAW | Complete JSON payload and file/ingestion metadata, retaining source versions |
| CLEAN | Typed relational match, player participation, delivery and official records |
| CONSUMPTION | Dimensions, facts and reporting views |

The warehouse uses ELT: load source data first, then transform it inside Snowflake.

## Proposed table grains

| Dataset | One row represents |
| --- | --- |
| Raw match | One ingested version of a source match document |
| Clean match | One current match |
| Match player | One player's participation for one team in one match |
| Clean delivery / delivery fact | One delivery event in a match, identified using innings, over and delivery-array position |
| Match official | One person's assignment to one official role in one match |
| Match fact | One current match, with team-role keys and match outcome |
| Player dimension | One identified player; prefer the source registry identifier over name-only matching |
| Team dimension | One team |
| Venue dimension | One identified venue; resolve naming differences explicitly |
| Date dimension | One calendar date |
| Match type dimension | One match type |
| Official dimension | One identified official |

Delivery facts need distinct player references for batter, bowler and non-striker, and distinct batting/bowling team references. Multiple officials and player-of-match awards must not multiply delivery rows when joined. Separate child tables or bridges will represent those relationships.

## Ingestion and revisions

- Preserve the complete payload, filename, match identifier, source revision, content hash and ingestion timestamp.
- Keep match identity separate from source file version and load identity.
- Define the accepted current revision per match before publishing clean and gold data.
- On a corrected match, replace or reconcile its affected child records transactionally. Upserting only new delivery keys would leave stale deliveries when a revision removes events.
- Validate uniqueness before `MERGE`; `MERGE` alone is not a guarantee against duplicate source keys.
- Prove safe reruns with an unchanged batch and with a revised-match test case.

The exact hash expression, tie-breaking policy and retention settings remain to be implemented and documented.

## Automation boundary

The first version uses manual file upload and batch `COPY INTO`. Later, streams, procedures and tasks will support incremental transformations. Azure Blob Storage, event notifications, an external stage and Snowpipe are planned for event-driven ingestion.

Uploading files into storage and obtaining files from Cricsheet are distinct operations. Source acquisition is manual in the initial scope.

## Metric definitions to resolve

- Batter runs versus total team runs, including extras.
- Legal deliveries and runs conceded for bowling economy.
- Bowler-attributable wickets versus team wickets.
- Treatment of ties, no-results, revised targets, super overs and incomplete innings.
- Win-percentage denominator and minimum sample size for rankings.

## Operations

Warehouse sizing, auto-suspend, role privileges, recovery settings and failure handling will be chosen during implementation. Tasks and pipes should be enabled only after the batch path passes validation. Monitor failures and reconcile source-to-reporting counts at each milestone.
