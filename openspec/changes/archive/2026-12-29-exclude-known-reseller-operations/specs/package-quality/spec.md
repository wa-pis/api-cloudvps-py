## MODIFIED Requirements

### Requirement: OpenAPI operation drift monitoring

A scheduled and manually dispatchable read-only workflow SHALL compare the live
v1/v2 method-path inventory against the committed endpoint manifest without
modifying repository or provider state. It SHALL exclude only explicitly listed
unsupported method-path pairs from added-operation failures and SHALL report
each present exclusion as unsupported in console and Actions summaries. A
supported manifest entry SHALL take precedence over an exclusion.

#### Scenario: Provider adds or removes an operation

- **GIVEN** the live OpenAPI inventory has an unexcluded addition or a supported-operation removal
- **WHEN** the drift workflow runs
- **THEN** the workflow fails with the added and removed method-path pairs
- **AND** does not update files or open issues automatically

#### Scenario: Known reseller billing operations are present

- **GIVEN** both schemas are available and only the four explicitly excluded v2 reseller operations differ from the manifest
- **WHEN** the drift workflow runs
- **THEN** it reports each present exclusion as unsupported without failing
- **AND** the excluded operations remain outside the supported SDK manifest

#### Scenario: Another reseller operation appears

- **GIVEN** the provider adds an unlisted reseller path or a new method on an excluded path
- **WHEN** the drift workflow runs
- **THEN** the workflow fails and reports the unexpected operation

#### Scenario: Exclusions coexist with a schema outage

- **GIVEN** one schema is unavailable and another contains only known excluded additions
- **WHEN** the drift workflow runs
- **THEN** it reports the exclusions but still returns status 2 for incomplete verification
