# Project roadmap

Repository planning and scaffolding are complete. All execution milestones remain pending unless checked below.

## Phase 1: Working batch pipeline

- [x] Establish repository, scope, initial architecture and roadmap.
- [ ] Download and explore the dataset; record 10 development files.
- [ ] Configure the Snowflake warehouse, database and schemas.
- [ ] Create the internal stage and JSON file format.
- [ ] Load raw payloads with file metadata.
- [ ] Transform matches, players, deliveries and officials.
- [ ] Validate source-to-clean counts, keys and run totals.
- [ ] Build and validate dimensions and facts.

## Phase 2: Reliable incremental automation

- [ ] Define and test revised-file and duplicate handling.
- [ ] Implement procedures and incremental transformations.
- [ ] Configure streams, tasks and task dependencies.
- [ ] Demonstrate safe reruns and new-file processing.
- [ ] Configure Azure storage, external stage and Snowpipe.
- [ ] Implement failure handling and pipeline monitoring.
- [ ] Demonstrate the complete automated path after file arrival.

## Phase 3: Analytics and portfolio evidence

- [ ] Define metrics and publish business queries.
- [ ] Build and validate a dashboard.
- [ ] Publish verified screenshots and execution evidence.
- [ ] Update the architecture diagram to match deployed objects.
- [ ] Verify setup instructions from a clean environment where feasible.
- [ ] Document limitations, costs and lessons learned.
- [ ] Prepare project-based interview explanations.

Maintain documentation and commit working SQL throughout all phases. Do not mark a milestone complete based only on writing its script.
