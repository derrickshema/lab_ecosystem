# Lab Ecosystem

A small, multi-service health IT platform that models the **outpatient laboratory workflow end to end**: a patient is registered and checked in, a provider orders tests, the lab collects specimens and releases results, and the results flow back to the chart and to the patient.

I'm building it to work through the problems clinical systems actually face: who owns which data, how a patient is identified across facilities, how staff access is scoped to a facility and role, and how results become meaningful outside the lab that produced them (LOINC, and later HL7 v2 and FHIR).

> **Status:** active development. The identity and access layer, the shared platform library, and the EHR's core clinical models are built. The lab workflow (catalog, specimens, results) is the current focus. See [Project status](#project-status) for exactly what exists today.

---

## The clinical workflow being modeled

```
Registration (EHR)     registers or finds the patient, assigns an MRN, checks them in → Encounter
Clinical manager (EHR) assigns the visit to a physician
Provider (EHR)         places a lab order, choosing tests from the lab's catalog
                          │  order sent to LabLenz
Lab technician (LabLenz) collects and tracks specimens, enters results, flags abnormal and critical values, releases
                          │  released results sent back to EHR
Provider (EHR)         reviews results in the chart and acknowledges critical values
Patient (Portal)       views released results from every facility they've visited
```

Each step belongs to a specific role, and every system enforces that role, so the software follows how a real clinic divides responsibility.

---

## Architecture

```mermaid
flowchart LR
    subgraph Identity["Identity / Platform"]
        ID[(identity_db<br/>users · facilities<br/>role grants)]
    end
    subgraph EHR["EHR"]
        E[(ehr_db<br/>patients · encounters<br/>lab orders)]
    end
    subgraph LabLenz["LabLenz (LIS)"]
        L[(lablenz_db<br/>LOINC · test catalog<br/>specimens · results)]
    end
    Portal["Patient Portal<br/>(planned)"]

    Identity -- "RS256 JWT<br/>(facility_id, org_role)" --> EHR
    Identity -- "RS256 JWT" --> LabLenz
    EHR -- "lab orders" --> LabLenz
    LabLenz -- "released results" --> EHR
    LabLenz -- "released results" --> Portal
```

| Service | Role | Owns |
|---|---|---|
| [**Identity**](apps/identity/) | Single sign-on for every app | Users, facilities, staff access grants (which role at which facility) |
| [**EHR**](apps/ehr/) | Electronic health record | Facility patient records (MRN), encounters, lab orders |
| [**LabLenz**](apps/lablenz/) | Laboratory information system | LOINC terminology, test catalog, specimens, results |
| [**labcore**](packages/labcore/) | Shared Python library | Token verification, role definitions, database helpers |
| [**infrastructure**](infrastructure/) | Local platform | PostgreSQL with one isolated database per service |

Each service is the **single source of truth** for its own domain. Others can hold read copies but must write through the owner's API. The full rules are in [DATA_OWNERSHIP.md](docs/architecture/DATA_OWNERSHIP.md).

---

## Design decisions with clinical reasons

These are the parts I'd most like to discuss, because each one comes from a clinical or safety concern and not only a technical one.

### Patient identity: facility MRN vs. platform identity
A person who visits two facilities has **two facility patient records**, each with its own MRN that is unique only within that facility. Both link to a single **platform patient identity** so the patient portal can show results across facilities.

- **Conservative matching.** When registration can't confidently match a patient, the system creates a new identity rather than guessing. Two records for one person can be merged later. A wrong link that shows one patient's results to another can't be safely undone.
- **Minimal disclosure.** A cross-facility match returns only the candidate's ID, never data from another facility.

### Facility-scoped, role-based access
Modeled on how Epic handles department and context selection at login:

- A user's identity is global, but **access is a grant**: a role at a specific facility. The same person can be a provider at a hospital and a lab technician at a reference lab.
- Users with several active grants **choose a facility at login**. The access token then carries `facility_id` and `org_role`, and every service scopes its queries and guards its routes by those claims.
- **Access is deactivated, never deleted.** When someone leaves, their grant is switched off and their user record stays, so the audit trail can still show who ordered or resulted a test.
- Roles: `registration_personnel`, `clinical_manager`, `provider`, `lab_technician`, `it_personnel`, plus a platform `super_admin`. Patients are deliberately **not** staff roles and can never pass a staff permission check.

### Centralized authentication with public-key tokens
Identity signs tokens with a **private RS256 key**. Every other service verifies them with the public key published at `/.well-known/jwks.json`. Services can check a token but can't create one, so a compromised downstream app can't forge a login.

### Encounter lifecycle
`CHECKED_IN → ASSIGNED → IN_PROGRESS → COMPLETED` (or `CANCELLED`). Every transition records who did it and when: the registrar who checked the patient in, the clinical manager who assigned the physician, and the physician.

### Clinical terminology: [ADR 0001](docs/architecture/decisions/0001-terminology-placement.md)
Results need to mean the same thing outside the lab that produced them, so catalog analytes map to **LOINC**. The ADR weighs a dedicated terminology service against keeping each code system in the service that uses it:

- **LOINC** lives in LabLenz behind its own module, in a global table that is intentionally *not* facility-scoped.
- **ICD-10-CM** (reason-for-test on orders) will live in the EHR.
- **SNOMED CT** and **CPT** are deferred. When a second service needs the same code system, that is the trigger to extract a shared terminology service.

### Patient safety rules in the lab design ([LabLenz scope](apps/lablenz/PROJECT_SCOPE.md))
- Results are auto-flagged against age- and sex-specific reference ranges and critical limits.
- **Critical values** alert the ordering provider, who must explicitly acknowledge them. Unacknowledged alerts escalate.
- Only **released** results reach the provider and the patient. Released results are immutable, and corrections go through an amendment.
- The planned AI-assisted catalog builder only produces **drafts**. AI-suggested reference ranges and critical limits require a named human reviewer before they go live.

---

## Project status

| Area | Status |
|---|---|
| Identity: login, refresh, password reset, email verification | ✅ Built |
| Identity: multi-facility login with facility selection | ✅ Built |
| Identity: facility and staff-grant management, RBAC guards | ✅ Built |
| RS256 tokens + JWKS, verified in every app via `labcore` | ✅ Built |
| Per-service PostgreSQL databases with isolated credentials | ✅ Built |
| EHR: Patient (facility MRN + platform link) and Encounter models, migrations | ✅ Built |
| LabLenz: LOINC terminology model and release-file profiling | 🔨 In progress |
| LabLenz: LOINC importer | 🔨 In progress |
| LabLenz: test catalog mapped to LOINC | ⏭ Next |
| EHR: registration and encounter APIs and UI | ⏭ Next |
| EHR → LabLenz orders, specimens, result entry and release | 📋 Planned |
| Critical value alerts and acknowledgment | 📋 Planned |
| ICD-10-CM reason-for-test on orders | 📋 Planned |
| HL7 v2 (ORM/ORU) and FHIR R4 (`ServiceRequest`, `Observation`, `DiagnosticReport`) interfaces | 📋 Planned |
| Patient portal | 📋 Planned |

---

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI, SQLModel / SQLAlchemy 2, Pydantic v2 |
| Database | PostgreSQL 16, Alembic migrations |
| Auth | RS256 JWT, JWKS, Argon2id password hashing |
| Frontend | SvelteKit, TypeScript, Tailwind CSS |
| Testing | pytest, Vitest, Playwright |
| Runtime | Docker, Docker Compose |

---

## Repository layout

```
apps/
  identity/     Consolidated auth service (users, facilities, role grants)
  ehr/          EHR backend + frontend
  lablenz/      Laboratory information system backend + frontend
packages/
  labcore/      Shared library: token verification, roles, DB helpers
infrastructure/ Shared local PostgreSQL
docs/
  architecture/ Data ownership rules and architecture decision records (ADRs)
```

---

## Running locally

Requires Docker. Start the services in this order. Each folder's README has the details.

```sh
# 1. Shared database (creates one database and user per service)
cd infrastructure && cp .env.example .env    # set POSTGRES_PASSWORD
docker compose up -d

# 2. Identity: generate signing keys, migrate, create the first admin
#    (see apps/identity/README.md for first-time setup)
cd ../apps/identity && docker compose up -d

# 3. Apps
cd ../ehr && docker compose up -d
cd ../lablenz && docker compose up -d
```

| Service | API | Docs |
|---|---|---|
| EHR | http://localhost:8000 | `/docs` |
| LabLenz | http://localhost:8001 | `/docs` |
| Identity | http://localhost:8002 | `/docs` |
| EHR frontend | http://localhost:3000 | |
| LabLenz frontend | http://localhost:3001 | |

All credentials in this repository are local development values only. No real patient data is used anywhere in this project.

---

## Further reading

- [Data ownership and clinical workflow](docs/architecture/DATA_OWNERSHIP.md)
- [ADR 0001: terminology placement](docs/architecture/decisions/0001-terminology-placement.md)
- [LabLenz project scope](apps/lablenz/PROJECT_SCOPE.md): roles, data model, safety risks, roadmap
- [Multi-tenancy patterns](apps/lablenz/MULTI_TENANCY.md)
- [Identity service](apps/identity/README.md) and [auth patterns](apps/identity/AUTH_PATTERNS.md)
