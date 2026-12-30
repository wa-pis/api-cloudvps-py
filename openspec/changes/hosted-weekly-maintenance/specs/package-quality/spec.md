## ADDED Requirements

### Requirement: Hosted weekly maintenance report

GitHub-hosted Actions SHALL run a weekly Tuesday 08:00 UTC maintenance report,
also available by manual dispatch, independently of the maintainer's computer.
It SHALL retain Monday OpenAPI monitoring and report schema drift separately
from schema unavailability using existing unsupported-operation exclusions.
It SHALL report the latest master push CI result, all open Dependabot PRs,
PyPI and checkout versions, and commits since the published version tag.
Expected pending dependency updates and unreleased changes SHALL be informational,
not trigger automatic merges or publication.

#### Scenario: Hosted weekly run succeeds

- **GIVEN** the maintainer's computer is unavailable and all remote data sources are healthy
- **WHEN** the Tuesday workflow runs
- **THEN** a Russian Actions summary reports the maintenance state without local execution
- **AND** version differences and open Dependabot PRs suggest review, not automatic changes

#### Scenario: A monitored source is unhealthy

- **GIVEN** schema drift, failed CI, or unavailable schema/GitHub/PyPI data
- **WHEN** the hosted workflow runs
- **THEN** it reports the failure and still attempts other available checks
- **AND** the workflow fails instead of falsely reporting a complete successful check

#### Scenario: Monitoring has no write authority

- **GIVEN** the hosted maintenance workflow's token
- **WHEN** it checks repository and package state
- **THEN** it uses only contents/actions/pull-request read permissions and public PyPI/schema reads
- **AND** it has no cloud credential and creates no resources, issues, merges, or releases

#### Scenario: Local heartbeat is replaced without a monitoring gap

- **GIVEN** the local heartbeat is active
- **WHEN** the hosted replacement is merged and manually verified
- **THEN** the local heartbeat is paused and its paused state is verified
- **AND** the operator documentation records GitHub schedule/notification limitations
