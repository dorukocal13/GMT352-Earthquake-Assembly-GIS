# W1 Deliverable: Mini-World, Stakeholders, and Requirements – I

## 1. Mini-World Definition
The system models the post-earthquake emergency assembly infrastructure within the administrative boundaries of **Çankaya District, Ankara**. The mini-world encompasses:
* **Neighborhoods:** Administrative divisions containing demographic totals and spatial boundaries.
* **Buildings:** Residential and public structures with estimated occupancy and vulnerability attributes.
* **Assembly Areas:** Designated open spaces (parks, schoolyards, squares) characterized by usable net area ($\text{m}^2$), maximum person capacity ($2.0\text{ m}^2/\text{person}$), infrastructure availability (water, electricity, sanitation), and operational status.
* **Road Segments:** Pedestrian and vehicular network links connecting buildings to assembly areas, tracked with operational status (`Open`, `Partially_Blocked`, `Blocked`).
* **Emergency Services:** Nearby hospitals and fire stations supporting assembly areas.
* **Capacity Allocations:** Spatial assignments linking each building's population to an optimal, reachable assembly area.

---

## 2. Stakeholders (Actors) and System Usage
1. **Municipal Urban Planners / GIS Analysts:** Analyze neighborhood capacity deficits, evaluate walking coverage zones, and register potential green spaces as backup assembly areas.
2. **AFAD / Emergency Operations Center (EOC) Operators:** Monitor real-time shelter occupancy, mark damaged/blocked road segments during an event, and trigger population reallocations.
3. **Citizens (Building Residents):** Query their assigned primary and backup assembly areas along with safe walking routes and distance estimates.
4. **Field Inspection Teams:** Conduct pre- and post-disaster site checks and update facility readiness (water, power, structural safety) directly in the database.

---

## 3. Initial System Requirements (Requirements – I)

### Functional Requirements
* **FR-1 (Spatial Data Management):** The system shall store polygon, line, and point geometries for neighborhoods, buildings, assembly areas, road segments, and emergency services in a unified coordinate reference system (EPSG:4326 / EPSG:32636).
* **FR-2 (Automated Capacity Calculation):** The system shall calculate the maximum capacity of each assembly area based on its usable net area ($\text{capacity} = \lfloor \text{usable\_area\_m2} / 2.0 \rfloor$) and track remaining available capacity.
* **FR-3 (Proximity & Accessibility Analysis):** The system shall identify all operational assembly areas within a $500\text{ m}$ walking threshold of any given building.
* **FR-4 (Deficit Detection):** The system shall identify neighborhoods where total building population exceeds total assembly area capacity.
* **FR-5 (Dynamic Status Updates):** Authorized operators and field teams shall be able to update the status of road segments (`Open` / `Blocked`) and assembly areas (`Available` / `Full` / `Unsafe`).

### Non-Functional Requirements
* **NFR-1 (Database Scale & Integrity):** Each core entity table in the relational-spatial database shall support and store at least 200 valid records enforced by primary keys, foreign keys, and spatial GiST indexes.
* **NFR-2 (Privacy & Security):** The database shall store zero personally identifiable information (PII); write permissions for status updates shall be restricted to authenticated operator roles.
* **NFR-3 (Interoperability):** Spatial layers shall follow OGC Simple Features standards in PostGIS so they can be directly visualized and queried in QGIS.
