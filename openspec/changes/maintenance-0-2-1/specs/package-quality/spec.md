## ADDED Requirements

### Requirement: Independent schema diagnostics

OpenAPI monitoring SHALL attempt every configured version even if another
schema is unavailable or invalid. It SHALL retry public downloads at most once,
write an Actions summary, and return 0 for a match, 1 for drift, or 2 when any
version cannot be verified. Failure SHALL NOT be reported as a match.

#### Scenario: v1 is unavailable while v2 has new operations

- **GIVEN** v1 cannot be fetched and v2 contains an additional operation
- **WHEN** monitoring runs
- **THEN** it reports both the v1 failure and the added v2 operation
- **AND** it exits with status 2

#### Scenario: Both inventories are available

- **GIVEN** both schemas can be fetched and parsed
- **WHEN** monitoring compares them with the committed manifest
- **THEN** it returns 0 if they match or 1 if either has added or removed operations
