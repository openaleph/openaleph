## 5.4.2-rc.3 (2026-12-16)

### Feat

- restrict number of investigations to create

### Fix

- **views**: remove unused import
- **views**: make investigations limit work

## 5.4.2-rc.2 (2026-12-15)

### Feat

- **healthz**: distinguish between container and application health check

### Fix

- **logic/entities**: fix mutable assertion on corrupted index data
- **archive**: fix kwarg in api view
- **archive**: pass through lakehouse convention instead
- **archive**: pass through extra kwargs
- **api/archive**: allow optimistic signing for lakehouse endpoints

## 5.4.2-rc.1 (2026-12-11)

### Fix

- **serializer**: dehydrate inlined property entities

## 5.4.2-rc.0 (2026-12-09)

### Feat

- **ci**: switch to commitizen, release workflow, changelog
- **ui**: first_seen,last_seen,last_change in entity detail screen
- use sentry integration via anystore

### Fix

- **deps**: openaleph-search from git for new properties, really
- **ui**: keep field range queries as one term in advanced search parsing
- **deps**: openaleph-search from git for new properties
- **resolver**: cap inlined entities

## 5.4.1 (2026-11-27)

### Fix

- **ui**: render pdf even if Page entities are not known (yet)

## 5.4.1-rc2 (2026-11-26)

### Fix

- **migrations**: re-order upgrade steps
- preserve uploaded filenames when ingest metadata omits them

### Refactor

- **ui**: simplify nginx, document reverse proxy
- **api**: remove cors/ratelimit/other reverse proxy concerns

## 5.4.1-rc1 (2026-11-25)

### Fix

- **ui**: use new static serve host

## 5.4.0 (2026-11-16)

## 5.4.0-rc3 (2026-11-15)

### Fix

- **docs**: raise the reindex throughput
- **profiles**: only refresh the given entity's profile fragment

## 5.4.0-rc2 (2026-11-04)

## 5.4.0-rc1 (2026-11-02)

### Feat

- **collection**: maintenance mode per collection
- **ui**: adapt new static layout for ftm-assets
- **cli**: add collection update
- **indexer**: sample id ranges for huge collections
- **cli**: exclude collections from reindex-full
- **indexer**: specify special queue name
- **indexer**: use id ranges from fragment store
- use unsafe serialization for index aggregator
- **reindex**: drop unused options, longer procrastinate stalled timeout
- **api/roles**: toggle suggest endpoint via setting
- **cli**: add collection configure

### Fix

- **search/query**: fix writeable collection id lookup
- **tests**: adapt new lakehouse
- **cli**: repair `aleph status` for new procrastinate status API
- **ui/queries**: exclude more unnecessary payloads
- **ui/queries**: reduce payload of document children queries
- **tasks**: serialize None id range payload
- **deps**: postgres extra
- **logic/collections**: re-add origin filter for xref reindex
- **cli**: rename collection configure command

## 5.3.3-rc3 (2026-09-16)

### Feat

- **cli**: stream all checksums

### Fix

- **cli**: ignore external lakehouse collections for checksums export

## 5.3.3-rc2 (2026-09-09)

### Fix

- **repo/archive**: adapt to new path convention logic

## 5.3.3-rc1 (2026-09-09)

### Feat

- **archive**: resolve blobs from external lakehouse
- **collection**: add lakehouse_uri field for external collections (db migration)

### Fix

- **ui**: really show share dialog for external collections
- **ui**: show share dialog for external collections
- **tests/archive_api**: drop unused public url test
- **repo/archive**: use custom base url for signing
- **tests/collections_api**: use non-casefile for testing

## 5.3.2 (2026-08-24)

## 5.3.2-rc4 (2026-08-24)

### Fix

- **tracer**: fix and test translation status roundtrip
- **views**: archive healthz, translation process tracer
- **settings**: boolify correctly (fixes #124)

## 5.3.2-rc3 (2026-08-24)

## 5.3.2-rc2 (2026-08-22)

### Fix

- **tests**: use non-admin user for non-admin test

## 5.3.2-rc1 (2026-08-21)

### Fix

- **collections**: honor --casefile flag for client collection create for admin users
- openaleph-search configure import
- sort order for dataset searches

## 5.3.1 (2026-08-07)

## 5.3.1-rc6 (2026-08-05)

### Feat

- **api/archive**: lower token expiry

## 5.3.1-rc5 (2026-07-31)

### Fix

- memory leak
- tab separator option
- missing import

## 5.3.1-rc4 (2026-07-29)

### Feat

- **xref**: optionally disable reify mentions
- text-based percolation endpoint (POST /api/2/percolate) (#107)
- **threads**: render truncated threads instead of refusing, raise page limit
- **threads**: show the thread view for Message entities, not just Email

## 5.3.1-rc3 (2026-07-17)

### Feat

- skip unnecessary archive url hop

### Fix

- **tests**: mock archive_api test correctly
- always fetch fresh archive signed url

## 5.3.1-rc2 (2026-07-15)

### Feat

- replace lxml with nh3 for html sanitizing

### Fix

- **docs/docker**: add missing ES env flag to example

## 5.3.1-rc1 (2026-07-05)

### Fix

- **queues**: honor dehydration setting
- **docker**: pass ftm schema commit explicitly

## 5.3.0 (2026-06-04)

### Fix

- **authz**: serialize is_investigator in token

## 5.3.0-rc18 (2026-05-27)

### Fix

- **cli**: Flag properly upgrade destructive

## 5.3.0-rc17 (2026-05-27)

## 5.3.0-rc16 (2026-05-26)

## 5.3.0-rc15 (2026-05-21)

## 5.3.0-rc14 (2026-05-17)

## 5.3.0-rc13 (2026-05-17)

## 5.3.0-rc12 (2026-05-17)

## 5.3.0-rc11 (2026-05-16)

## 5.3.0-rc10 (2026-05-04)

## 5.3.0-rc9 (2026-04-29)

### Refactor

- Refactor EntityView modes to reuse components

## 5.3.0-rc8 (2026-04-29)

### Feat

- **ui**: Render SearchFacet in entity tabs as well

### Fix

- **ui/selectors**: Fix screwed up captions
- **query**: Fix limit in MessageThreadQuery

## 5.3.0-rc7 (2026-04-27)

## 5.3.0-rc6 (2026-04-27)

## 5.3.0-rc5 (2026-04-25)

### Feat

- **api/entities**: MultiMentionsQuery endpoint

## 5.3.0-rc4 (2026-04-25)

### Fix

- **ui/selectors**: Fix screwed up captions
- openapi.json api path
- **api/entities**: Include required props for Email
- **api/entities**: Fix thread endpoint for no threads

### Refactor

- mkdocs -> zensical

### Perf

- **ui/queries**: Dehydrate MentionsQuery

## 5.3.0-rc3 (2026-04-23)

## 5.3.0-rc2 (2026-04-23)

## 5.3.0-rc1 (2026-04-22)

### Feat

- **api/entities**: Add mentions endpoint (reverse percolator)
- **entities_api**: Add percolation endpoint
- **entities_api**: Sketch out message threads endpoint

### Fix

- formatting
- **query/threads**: Get the props we need
- **api/entities**: Fix thread traversal, add preview snippets
- manual delimiter selection, use source file as base

### Refactor

- Refactor thread endpoint to return full tree

## 5.2.1 (2026-04-13)

### Fix

- link

## 5.2.1-rc5 (2026-04-08)

## 5.2.1-rc4 (2026-04-08)

### Fix

- **entities_api/translate**: Properly guard source language

## 5.2.1-rc3 (2026-04-07)

## 5.2.1-rc2 (2026-04-07)

### Fix

- **entities_api/translate**: Fix language lookup

## 5.2.1-rc1 (2026-04-07)

### Feat

- **translations**: Select target language via UI

### Fix

- **logic/entities**: Should translate < 3 pages
- **queues**: Properly pass through priority
- **ui/HomeScreen**: Take care of the children

## 5.2.0 (2026-03-11)

### Fix

- **xref**: Fix export
- **model/collection**: Enforce new dataset name convention

### Perf

- **xref**: Only reindex what's necessary after xref

## 5.2.0-rc19 (2026-03-11)

## 5.2.0-rc18 (2026-03-10)

### Feat

- **HomeScreen**: Add HighlightTopics

## 5.2.0-rc17 (2026-03-09)

### Fix

- **logic/entities**: Validate better
- **query/xref**: Fix sort

### Perf

- **xref**: Only delete existing results if requested

## 5.2.0-rc16 (2026-03-09)

### Perf

- **serializer**: Only add archive urls if needed
- stdlib json -> orjson
- **resolver**: Fix and improve entities cache usage

## 5.2.0-rc15 (2026-03-08)

### Feat

- **search**: Add metrics aggregations to result
- **EntityReferencesMode**: Make sortable

### Fix

- try to get that right

## 5.2.0-rc14 (2026-03-07)

### Fix

- **query**: Fix NotificationsQuery sorting

## 5.2.0-rc13 (2026-03-06)

### Perf

- **ui/queries**: MLT: Don't render highlights

## 5.2.0-rc12 (2026-03-05)

## 5.2.0-rc11 (2026-03-05)

### Fix

- well, really
- **logic/entities**: Make should_translate work

## 5.2.0-rc10 (2026-03-04)

## 5.2.0-rc9 (2026-03-02)

## 5.2.0-rc8 (2026-03-02)

### Perf

- **serializer**: Only check for processing and triggers if needed

## 5.2.0-rc7 (2026-02-27)

### Feat

- Trace translation status for frontend

## 5.2.0-rc6 (2026-02-25)

### Fix

- **queue/ingest**: Ensure to preserve all doc metadata

## 5.2.0-rc5 (2026-02-25)

## 5.2.0-rc4 (2026-02-25)

### Fix

- **index/collections**: Don't count too many things
- **logic/entities**: Fix should_translate check

## 5.2.0-rc3 (2026-02-23)

## 5.2.0-rc2 (2026-02-23)

### Feat

- Add processing endpoints to frontend serialization
- **api/entities**: Add processing trigger endpoints

### Fix

- **ui/EntityImage**: Properly catch no id
- **ui/AdvancedSearch**: Adopt proximity/fuzzynes to ES caps

## 5.2.0-rc1 (2026-02-19)

### Feat

- **model**: Mark collection as externally managed
- **views/entities**: Add ingest trigger
- **xref**: Add nomenklatura algorithms
- **xref**: Add nomenklatura algorithms

### Fix

- Re-enable custom columns in search result views

### Refactor

- **discover, facet**: Adapt sampled aggregations if any
- **ui**: Get included columns from url hash instead of localStorage
- Refactor local dev setup and docker multi-stages

## 5.1.0 (2025-12-19)

## 5.1.0-rc12 (2025-12-17)

## 5.1.0-rc11 (2025-12-16)

## 5.1.0-rc10 (2025-12-16)

### Feat

- **cli**: Re-ingest files from a list of ids

### Fix

- **cli**: upsi
- **procrastinate**: Fix pass through priority kwarg

## 5.1.0-rc9 (2025-11-24)

### Fix

- ValueEntity -> EntityProxy
- **cli**: Fix validate-foreign-ids command failure
- **docs**: Add missing worker queue

### Refactor

- Rename get_entity util function

## 5.1.0-rc8 (2025-11-07)

### Feat

- **search**: Optionally match on synonyms

### Fix

- **ui/DateFacet**: Fix potentially broken timestamp labels

## 5.1.0-rc7 (2025-11-05)

### Fix

- upsi

## 5.1.0-rc6 (2025-11-04)

## 5.1.0-rc5 (2025-11-04)

### Feat

- **cli**: Add reindex-entity command

### Fix

- **logic/collections**: Don't count too much for status
- **cli/reindex**: Properly parse human dates

### Perf

- **ui/queries**: Exclude properties in more places
- Exclude properties from search query response

## 5.1.0-rc4 (2025-10-30)

## 5.1.0-rc3 (2025-10-30)

### Feat

- **cli**: Add aggregate-model command, log instead of print
- **reindex**: Reindex selected schemata
- **cli**: Re-ingest document by id

### Fix

- use openaleph-procrastinate@git fixed pool

### Perf

- **cli/reindex**: Add optional timestamp range
- **injdex-diff**: Use streaming pointer merge

## 5.1.0-rc2 (2025-10-20)

### Fix

- **index**: Enforce namespacing
- incorrect preview logic for non-pages documents
- **cli**: Explicitly set model flag

### Perf

- **tasks/reindex**: Queue batches by default
- **reindex**: Make re-do of mappings optional
- **logic/collections**: Reindex in parallel batches
- **reindex**: Optionally skip model aggregation
- **collections**: Get batched aggregator ids for diff

## 5.1.0-rc1 (2025-10-13)

### Feat

- **manage**: Add index diff reporting & fixing
- **tagging**: Add tag logic to UI
- **collections**: Add taggable field to model, api and ui
- **model**: Add tag table

### Fix

- **mappings**: Make sure they survive reindexing as well
- **tags**: Make tags survive reindexing
- **xref**: Disable concurrency for xref indexer
- **logic/discover**: Avoid auth db call
- **collections_api**: Fix discovery compute if not in cache
- **tasks**: Add management queue to job cleanup
- **entities_api/similar**: Disable score cutoff to not confuse frontend
- **logic/expand**: Always group by schema/prop
- **entitysets_api**: Pass through auth obj correctly to parser
- **logic/expand**: Fix _counted_msearch for multi-schema indexes
- fallbacks in compose file
- env var
- **tasks**: Add management queue to job cleanup

### Refactor

- **reingest**: Flush by default
- Fix model imports to avoid circular imports

## 5.0.2 (2025-09-09)

## 5.0.1 (2025-09-04)

### Feat

- **cli**: Add cancel-all command

### Fix

- **ui/EntityMap**: Make lodash globally available for maplibre-gl

### Perf

- **procrastinate**: Add periodic job cleanup

## 5.0.0 (2025-09-01)

### Fix

- page result preview for second search bar searches
- broken page links on preview
- Fix collection foreign_id to valid dataset name
- Something is wrong here
- TMP install ftm from fix branch
- **procrastinate/util**: Find more collections

## 5.0.0-rc11 (2025-09-01)

### Feat

- **ui**: Add CollectionDiscoveryMode to investigation views

### Fix

- **logic/discover**: Filter by collection_id

## 5.0.0-rc10 (2025-08-31)

## 5.0.0-rc9 (2025-08-31)

### Feat

- Dataset terms discovery
- More like this document similarity endpoint

### Fix

- Add filters to serialized result to be able to filter the same from sub frontend calls

## 5.0.0-rc8 (2025-08-29)

## 5.0.0-rc7 (2025-08-28)

### Feat

- Add significant terms aggregation to user search

### Fix

- broken doc links

### Refactor

- model.get_proxy -> get_entity_proxy for ValueEntity

### Perf

- Reduce xref time by 50%

## 5.0.0-rc6 (2025-08-28)

### Refactor

- openaleph-search

## 5.0.0-rc5 (2025-08-18)

### Fix

- **docker**: Remove procrastinate init in entrypoint

## 5.0.0-rc4 (2025-08-18)

### Fix

- **index/util**: Add a partial date format seen in the wild
- **ui/TextViewer**: Show error if no `bodyText` available
- cancel_collection -> queue_cancel_collection

### Refactor

- Refactor status screen for procrastinate

## 5.0.0-rc3 (2025-08-14)

### Perf

- **tasks**: Make cancel dataset an async deferred job

## 5.0.0-rc2 (2025-08-11)

### Feat

- **tasks**: Add hourly stalled job retries

### Fix

- Fix collection processing status for detail view
- **queues**: Avoid circular imports
- **api/status**: Only show dataset if it is doing something

### Refactor

- cancel_queue -> cancel_collection, Tweaks
- Consolidate queues, add dataset status lookup, fix prometheus

### Perf

- **tasks**: Retry stalled more often

## 5.0.0rc1 (2025-08-03)

### Feat

- Connect aleph with procrastinated ingest-file
- Connect aleph with procrastinated ingest-file

### Fix

- **queues**: Ensure sync app
- Properly use aleph procrastinate app to defer during test runtime
- **tasks**: Properly use aleph context for procrastinate tasks
- upsi
- **tasks**: Properly use aleph context for procrastinate tasks
- upsi

### Refactor

- Restructure procrastinate tasks and queues for testing

## 3.19.0 (2025-07-19)

### Fix

- **index/entities**: Add geopoint for all schemata with geopoints
- Fix version string in api app metadata
- image tags in doc

## 3.18.6 (2025-07-07)

## 3.18.5 (2025-05-21)

## 3.18.4 (2025-05-21)

### Feat

- Expose contains_ai properties to ui and make editable
- Display remote profile images for Entities

### Fix

- **components/EntityImage**: Reset image on error

## 3.18.3 (2025-05-20)

## 3.18.1 (2025-05-13)

## 3.18.0 (2025-05-13)

### Feat

- **ui**: Add EntitiesNearbyMode
- Add geo distance query and api endpoint
- Add `geo_point` field to Address index
- Display a map for AddressEntities

### Fix

- maybe this
- hrmpf
- damn
- **ui**: Fix nginx.conf for docker build

## 3.17.0-02 (2024-11-12)

### Fix

- **bump2version**: Remove unused setup.py file

## 3.17.0 (2024-05-27)

## 3.17.0-rc2 (2024-05-26)

## 3.17.0-rc1 (2024-05-23)

### Feat

- Keep Dependabot versions in sync

## 3.15.6 (2024-04-18)

## 3.15.6-rc1 (2024-04-18)

### Feat

- Keep Dependabot versions in sync

## 3.15.5 (2024-01-22)

## 3.15.5-rc3 (2024-01-22)

## 3.14.3 (2023-06-26)

## 3.14.3-rc1 (2023-06-26)

## 3.14.2 (2023-06-20)

## 3.14.2-rc5 (2023-05-16)

## 3.14.2-rc4 (2023-05-12)

## 3.14.2-rc3 (2023-05-12)

## 3.14.2-rc2 (2023-05-12)

## 3.14.2-rc1 (2023-05-11)

## 3.15.1 (2023-09-08)

## 3.15.1-rc2 (2023-07-25)

## 3.15.1-rc1 (2023-07-13)

## 3.15.4-rc1 (2023-10-31)

## 3.15.3 (2023-10-18)

## 3.15.3-rc1 (2023-10-18)

## 3.15.2 (2023-10-18)

## 3.15.2-rc2 (2023-09-20)

## 3.15.2-rc1 (2023-09-13)

## 3.14.1-rc17 (2023-05-04)

## 3.14.1-rc16 (2023-05-03)

## 3.14.1-rc15 (2023-05-03)

## 3.14.1-rc14 (2023-05-03)

## 3.14.1-rc13 (2023-05-03)

## 3.14.1-rc12 (2023-05-03)

## 3.14.1-rc11 (2023-05-03)

## 3.14.1-rc10 (2023-05-01)

## 3.14.1-rc9 (2023-04-28)

## 3.14.1-rc8 (2023-04-28)

## 3.14.0 (2023-04-12)

## 3.14.0-rc11 (2023-03-30)

## 3.14.0-rc10 (2023-03-30)

## 3.14.0-rc9 (2023-03-29)

## 3.14.0-rc8 (2023-03-29)

## 3.14.0-rc7 (2023-03-29)

## 3.14.0-rc6 (2023-03-24)

## 3.14.0-rc5 (2023-03-21)

## 3.14.0-rc4 (2023-03-20)

## 3.14.0-rc3 (2023-03-09)

## 3.14.0-rc2 (2023-03-09)

## 3.14.0-rc1 (2023-03-07)

## 3.13.1-rc2 (2022-12-26)

## 3.13.1-rc1 (2022-12-12)

## 3.13.0 (2022-11-21)

## 3.13.0-rc1 (2022-11-09)

## 3.12.7 (2022-10-11)

## 3.12.7-rc4 (2022-10-07)

## 3.12.7-rc3 (2022-10-05)

## 3.12.7-rc2 (2022-10-04)

## 3.12.7-rc1 (2022-10-03)

## 3.12.6 (2022-07-25)

## 3.12.6-rc1 (2022-07-19)

## 3.12.5-rc1 (2022-07-19)

## 3.12.4 (2022-06-13)

## 3.12.3 (2022-06-01)

## 3.12.2 (2022-03-28)

## 3.12.1 (2022-02-15)

## 3.12.0 (2022-02-02)

## 3.11.1 (2021-10-20)

### Fix

- document upload

## 3.11.0 (2021-08-25)

## 3.10.5 (2021-06-28)

## 3.10.4 (2021-06-08)

## 3.10.3 (2021-06-08)

## 3.10.2 (2021-05-25)

## 3.10.1 (2021-05-07)

## 3.10.0 (2021-04-21)

## 3.9.13 (2021-04-01)

## 3.9.12 (2021-03-05)

### Fix

- network diagram import

## 3.9.11 (2021-02-10)

## 3.9.10 (2021-01-25)

### Fix

- versions; change to 3.9.9

## 3.9.9 (2021-01-12)

## 3.9.8 (2020-12-19)

### Fix

- pairwise bug

## 3.9.7 (2020-12-05)

## 3.9.6 (2020-11-28)

### Fix

- deleteEntityDialog passing entity instead of id to delete action

## 3.9.5 (2020-11-14)

### Fix

- for entitySet id not being passed in mapping editor add entity set callback

## 3.9.4 (2020-10-21)

## 3.9.3 (2020-10-07)

## 3.9.2 (2020-09-26)

## 3.9.1 (2020-09-18)

## 3.9.0 (2020-09-01)

## 3.8.9 (2020-08-03)

## 3.8.8 (2020-07-22)

## 3.8.7 (2020-07-17)

### Fix

- table viewer to always be ltr

## 3.8.6 (2020-07-13)

## 3.8.5 (2020-07-06)

## 3.8.4 (2020-07-01)

## 3.8.3 (2020-06-29)

## 3.8.2 (2020-06-23)

## 3.8.1 (2020-06-16)

## 3.8.0 (2020-06-10)

## 3.7.3 (2020-05-26)

## 3.7.2 (2020-05-13)

### Fix

- up icons

## 3.7.1 (2020-04-30)

## 3.7.0 (2020-04-20)

## 3.6.4 (2020-04-07)

### Fix

- test

## 3.6.3 (2020-03-30)

## 3.6.2 (2020-03-21)

## 3.6.0 (2020-03-15)

## 3.5.1 (2020-02-24)

## 3.5.0 (2020-02-07)

## 3.4.9 (2020-02-06)

## 3.4.8 (2020-02-06)

## 3.4.7 (2020-02-05)

## 3.4.6 (2020-01-31)

## 3.4.5 (2020-01-27)

## 3.4.4 (2020-01-19)

## 3.4.3 (2020-01-07)

## 3.4.2 (2019-12-11)

## 3.4.1 (2019-12-05)

## 3.4.0 (2019-12-02)

## 3.3.8 (2019-11-22)

### Fix

- oauth

## 3.3.7 (2019-11-20)

### Fix

- tests

## 3.3.6 (2019-11-04)

## 3.3.5 (2019-11-03)

## 3.3.4 (2019-11-02)

### Fix

- arg parsing in mappings api

## 3.3.3 (2019-10-30)

## 3.3.2 (2019-10-08)

## 3.3.1 (2019-10-03)

### Fix

- for safari position fixed overflow issue on entity preview

## 3.3.0 (2019-09-26)

## 3.2.12 (2019-09-20)

## 3.2.11 (2019-09-20)

### Fix

- tests

## 3.2.10 (2019-09-10)

## 3.2.9 (2019-08-29)

## 3.2.8 (2019-08-21)

## 3.2.7 (2019-08-01)

## 3.2.5 (2019-07-16)

### Fix

- variable

## 3.2.4 (2019-07-10)

### Fix

- variable

## 3.2.3 (2019-07-05)

### Fix

- tests

## 3.2.2 (2019-07-03)

## 3.2.1 (2019-07-01)

## 3.2.0 (2019-06-26)

### Fix

- for issue similar to https://github.com/strapi/strapi/issues/3476

### Refactor

- indexing code a bit

## 3.1.3 (2019-06-06)

## 3.1.2 (2019-05-06)

## 3.1.1 (2019-04-24)

## 3.1.0 (2019-04-23)

## 3.0.3 (2019-03-23)

## 3.0.2 (2019-03-13)

## 3.0.1 (2019-03-11)

## 3.0.0 (2019-03-07)

## 2.3.6 (2019-02-10)

## 2.3.5 (2019-01-18)

## 2.3.4 (2019-01-10)

## 2.3.3 (2019-01-10)

## 2.3.2 (2018-12-27)

## 2.3.1 (2018-12-21)

## 2.3.0 (2018-12-07)

## 2.2.3 (2018-11-07)

## 2.2.2 (2018-10-31)

### Fix

- up none queries
- graph argument

## 2.2.1 (2018-10-17)

### Fix

- collection view default
- up views menu mode logic
- up pattern tests
- up unit tests
- erroneous call
- authz issue in sitemap

### Refactor

- views menu logic

## 2.1.5 (2018-08-15)

### Fix

- for tests

### Refactor

- import
- query logging

## 2.1.4 (2018-08-10)

### Fix

- up API executable
- ui image names

## 2.1.3 (2018-07-23)

### Fix

- asserted response codes
- up tests
- asserted response codes
- up tests

## 2.1.2 (2018-07-19)

### Fix

- some bugs in NER
- import

## 2.1.1 (2018-06-18)

## 2.1.0 (2018-05-29)

### Fix

- load error for detached objects.
- down command

## 2.0.13 (2018-04-26)

## 2.0.12 (2018-04-16)

## 2.0.11 (2018-04-12)

## 2.0.10 (2018-04-12)

## 2.0.9 (2018-04-12)

## 2.0.8 (2018-04-11)

## 2.0.7 (2018-04-11)

## 2.0.6 (2018-04-11)

### Fix

- travis sign-in to docker hub

## 2.0.5 (2018-04-10)

## 2.0.4 (2018-04-09)

## 2.0.3 (2018-04-06)

## 2.0.1 (2018-03-28)

### Fix

- variable name in collections editor.
- forgotten injectIntl
- polyglot fuckup
- typo
- up source filter names
- up tests.
- tests
- tests
- broken test
- warnings
- test
- up fields with existing values.
- ES usage of _all
- bugs and tests.
- up call to merge data
- up facets test
- xref tests
- up endpoint name.
- path arg
- up a test
- up filters a little more.
- unquote on None errors
- typo
- record generation
- lang support
- dep
- dep
- up lead mapping
- alerting
- small JS syntax errors;
- up entity autocomplete.
- home page filters
- more deps

### Refactor

- namedmultiselect into country.
- excel generator a little, /cc @rhiaro
- entities indexing.
- similar entities API.

## 1.1 (2016-11-21)

### Fix

- up local install settings (2)
- up local install settings
- tests
- entities link
- a little js issue.
- check
- DPI issue in OCR. This has resulted in horrible OCR outcomes
- tests
- up logging
- up some copy
- scheduled run
- bug
- handling of missing collections in API
- double showing of entities.
- migration.

## 1.0 (2016-05-31)

### Fix

- graph bug
- test
- command-line for beat in docker-compose.yml
- import
- deps after extractors
- imports
- function call
- up
- alert manager link.
- pdf url failures
- ingest of tiffs, fixes #20
- API
- body check
- table bug
- json
- table queries.
- latinization in tables
- stupid bugs
- json serialization
- dir crawler, tabular queries
- import
- analyzer bug
- up the graph controller.
