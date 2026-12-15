# W1 Deliverable: Mini-World, Stakeholders, and Requirements – I

## 1. Mini-World Definition
The system implements a **reproducible, globally transferable geospatial data model** for urban post-earthquake emergency assembly management, validated through a metropolitan-scale pilot study covering **Ankara Province, Türkiye** (spanning both dense central districts and peripheral neighborhoods). Wherever standard spatial and demographic inputs exist, the mini-world encompasses:
* **Neighborhoods:** Administrative divisions (`district_name`, `neighborhood_name`, `city_code`) containing demographic totals and spatial boundaries.
* **Buildings:** Residential and public structures with estimated occupancy and vulnerability attributes.
* **Assembly Areas:** Designated open spaces (parks, schoolyards, squares) characterized by usable net area ($\text{m}^2$), configurable per-capita capacity ($2.0\text{ m}^2/\text{person}$ default), infrastructure availability (water, electricity, sanitation), and operational status.
* **Road Segments:** Pedestrian and vehicular network links connecting buildings to assembly areas, tracked with operational status (`Open`, `Partially_Blocked`, `Blocked`).
* **Emergency Services:** Nearby hospitals and fire stations supporting assembly areas.
* **Capacity Allocations:** Spatial assignments linking each building's population to an optimal, reachable assembly area.

---

## 2. Stakeholders (Actors) and System Usage
1. **Municipal Urban Planners / GIS Analysts:** Import local city datasets (OSM + census statistics), analyze district/neighborhood capacity deficits, evaluate walking coverage zones, and register potential green spaces as backup assembly areas.
2. **Civil Defense / Emergency Operations Center (EOC) Operators (e.g., AFAD):** Monitor real-time shelter occupancy, mark damaged or blocked road segments during a seismic event, and trigger dynamic population reallocations.
3. **Citizens (Building Residents):** Query their assigned primary and backup assembly areas along with safe walking routes and distance estimates.
4. **Field Inspection Teams:** Conduct pre- and post-disaster site checks and update facility readiness (water, power, structural safety) directly in the database.

---

## 3. Initial System Requirements (Requirements – I)

### Functional Requirements
* **FR-1 (City-Agnostic Spatial Data Management):** The system shall store polygon, line, and point geometries for neighborhoods, buildings, assembly areas, road segments, and emergency services in **WGS 84 (EPSG:4326)** and perform accurate metric distance/area computations using PostGIS `geography` types (or local UTM projections such as `EPSG:32636` for Ankara), enabling deployment in any city worldwide without schema modification.
* **FR-2 (Automated & Configurable Capacity Calculation):** The system shall calculate the maximum capacity of each assembly area based on its usable net area and configurable per-capita standard ($\text{capacity} = \lfloor \text{usable\_area\_m2} / \text{unit\_area\_per\_person} \rfloor$, default $2.0\text{ m}^2$) and track remaining available capacity.
* **FR-3 (Proximity & Accessibility Analysis):** The system shall identify all operational assembly areas within a configurable safe walking threshold (default $500\text{ m}$) of any given building.
* **FR-4 (Multi-Scale Deficit Detection):** The system shall identify neighborhoods and districts where total building population exceeds total assembly area capacity.
* **FR-5 (Dynamic Status Updates):** Authorized operators and field teams shall be able to update the status of road segments (`Open` / `Partially_Blocked` / `Blocked`) and assembly areas (`Available` / `Full` / `Unsafe`) with audit timestamps.

### Non-Functional Requirements
* **NFR-1 (Database Scale & Integrity):** Each core entity table in the relational-spatial database shall support and store at least 200 valid records enforced by primary keys, foreign keys, and spatial GiST indexes.
* **NFR-2 (Global Privacy & Security Compliance):** The database shall store zero personally identifiable information (PII) in compliance with GDPR and KVKK; write permissions for status updates shall be restricted to authenticated operator roles.
* **NFR-3 (Open Standards & Interoperability):** Spatial layers shall follow OGC Simple Features standards in PostGIS so any municipality or researcher can ingest open datasets (OSM, GeoJSON, Shapefile) and visualize results directly in QGIS.
