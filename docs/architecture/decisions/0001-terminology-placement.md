# ADR 0001: Store terminology in owning services; defer a terminology service

- Status: Accepted
- Date: 2026-10-26

## Context

The ecosystem needs standard clinical code systems so data can be shared and understood across services and facilities:

- **LOINC** — catalog analytes in LabLenz must map to LOINC so results are understood outside the facility that produced them (EHR, patient portal, cross-facility trending).
- **ICD-10-CM** — lab orders in EHR carry a reason-for-test diagnosis code to support medical necessity.
- **SNOMED CT** — will eventually be needed by both LabLenz (specimen types, qualitative results) and EHR (problem list).
- **CPT** — will eventually be needed by both LabLenz (catalog billing codes) and EHR (charges).

Constraints:

- The project is built and operated by a single developer; every additional service adds deployment, migration, monitoring, and availability cost.
- Code systems are versioned and released periodically (LOINC twice a year), so wherever they live they need a repeatable import process.
- Per [DATA_OWNERSHIP.md](../DATA_OWNERSHIP.md), services reference each other's data by plain identifiers, never cross-database foreign keys.

## Options considered

### A. Dedicated terminology service now

A standalone service owning all code systems, exposing FHIR-style terminology operations (`$lookup`, `$validate-code`, search).

- ✅ Single source of truth; one importer per code system; matches the industry terminology-server pattern.
- ❌ Another service to run before more than one consumer needs it.
- ❌ Catalog validation becomes a network dependency.
- **Rejected for now** — the cost arrives before the benefit; only LOINC is needed today, by one service.

### B. Each code system lives in the service that primarily uses it *(chosen)*

- ✅ No new service; terminology sits next to the data that uses it.
- ✅ No network call to validate codes.
- ❌ Code systems used by several services (SNOMED, CPT) could end up duplicated.

### C. Bundle code system data in the shared `packages/labcore` library

- ✅ Every service gets the same data without a network call.
- ❌ Large, versioned reference data shipped inside a code library; updating LOINC means re-releasing and redeploying every consumer.
- ❌ Licensed content (CPT, SNOMED CT) would be bundled into every service's build.
- **Rejected** — couples reference-data releases to code releases.

## Decision

Adopt **Option B** for version one:

- **LOINC** lives in **LabLenz** as a self-contained terminology module (its own models, importer, and query functions). Its table is **global** — intentionally *not* facility-scoped (no `facility_id`), since all facilities share the same LOINC content. The rest of LabLenz accesses LOINC only through that module's interface.
- **ICD-10-CM** lives in **EHR**.
- Other tables store codes as plain columns (e.g. `loinc_code = "718-7"`), optionally with a cached display name — never as foreign keys into a terminology table owned by another service.
- **SNOMED CT** and **CPT** are **deferred**; neither is introduced in version one.

**Revisit trigger:** when a second service needs the same code system, extract a dedicated terminology service (Option A) rather than duplicating the data.

## Consequences

- ✅ No additional service to deploy or keep available; code validation is local.
- ✅ Facilities can configure their catalogs against LOINC immediately.
- ❌ Each service that owns a code system maintains its own importer and release updates.
- ❌ When SNOMED CT or CPT arrive, they are likely shared and will trigger the extraction work described above.
- ⚠️ Extraction cost is reduced by keeping LOINC isolated behind its own module; code outside the module must not query the LOINC table directly.
- ⚠️ The global LOINC table is an intentional exception to LabLenz's per-facility tenancy pattern ([MULTI_TENANCY.md](../../../apps/lablenz/MULTI_TENANCY.md)) and should be commented as such in the model.
