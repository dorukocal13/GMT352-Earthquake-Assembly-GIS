# W2 Deliverable: Detailed System Requirements (Requirements – II)

## 1. Refinement of Functional Requirements
Building upon W1, the functional requirements are formalized into deterministic spatial database rules and actor-specific workflows:

* **FR-1 (Standardized Multi-City Spatial Schema):**
  * All geometries shall be stored in **WGS 84 (`EPSG:4326`)** using OGC Simple Features (`MultiPolygon`, `Polygon`, `LineString`, `Point`) and indexed with PostGIS `GiST` spatial indexes.
  * All metric distance and area operations shall use PostGIS `geography` casting (or dynamic UTM projection such as `EPSG:32636` for Ankara) to ensure sub-meter accuracy across any city worldwide.
* **FR-2 (Capacity & Debris-Safety Rules):**
  * Maximum shelter capacity shall be derived via $\text{max\_capacity} = \lfloor \text{usable\_area\_m2} / \text{unit\_area\_per\_person} \rfloor$ (default: $2.0\text{ m}^2/\text{person}$).
  * To prevent structural collapse hazards (as identified in Kaya et al., 2026), assembly area polygons must maintain a minimum safe clearance buffer (`ST_DWithin` $\ge 15\text{ m}$) from adjacent high-rise building footprints.
* **FR-3 (Primary & Backup Shelter Allocation):**
  * Each residential building shall be assigned a **Primary (`priority_rank = 1`)** and a **Backup (`priority_rank = 2`)** assembly area within a safe walking threshold ($\le 500\text{ m}$ for general population; $\le 300\text{ m}$ priority weighting for buildings with high elderly/disabled ratios).
  * An allocation is valid only if `current_occupancy + assigned_population <= max_capacity` and `operational_status IN ('Available', 'Near_Capacity')`.
* **FR-4 (Dynamic Disruption & Re-routing):**
  * When an EOC operator marks a `ROAD_SEGMENTS` record as `'Blocked'` or an `ASSEMBLY_AREAS` record as `'Full'` or `'Unsafe'`, affected `CAPACITY_ALLOCATIONS` records shall transition to `'Rerouted'` and query the next nearest viable assembly area.
* **FR-5 (SDG 11 & Urban Planning Analytics):**
  * The system shall compute neighborhood-level KPIs: (a) total capacity surplus/deficit ($\text{persons}$), (b) percentage of population within $500\text{ m}$ of an operational shelter (SDG 11.7), and (c) additional capacity gained by activating `'Potential_Park'` sites.

---

## 2. Refinement of Non-Functional & Data Integrity Requirements
* **NFR-1 (Referential & Domain Integrity):** Enforced via Primary Keys, Foreign Keys (`ON DELETE RESTRICT`), `CHECK` constraints on positive areas/populations, and enumerated status domains.
* **NFR-2 (Minimum Dataset Scale):** Each of the 6 core tables (`NEIGHBORHOODS`, `BUILDINGS`, `ASSEMBLY_AREAS`, `ROAD_SEGMENTS`, `EMERGENCY_SERVICES`, `CAPACITY_ALLOCATIONS`) shall contain at least **200 valid records** combining real OpenStreetMap/census data from Ankara with spatially consistent synthetic attributes.
* **NFR-3 (Privacy & Auditability):** Zero PII columns are permitted (GDPR & KVKK compliant). All status mutations on `ROAD_SEGMENTS` and `ASSEMBLY_AREAS` must record a `last_updated` UTC timestamp.
* **NFR-4 (Query Performance):** Spatial proximity and capacity aggregation queries across $\ge 1,200$ total records shall execute in under $500\text{ ms}$ using `GiST` and B-tree indexes.
