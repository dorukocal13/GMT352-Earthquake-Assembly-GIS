# A Globally Scalable Geospatial System for Urban Earthquake Assembly Area Capacity and Accessibility Management (Pilot Case Study: Ankara, Türkiye)

**Course:** GMT 352 – Geographical Information Systems (Hacettepe University)  
**Instructor:** Assoc. Prof. Berk Anbaroğlu
**Student:** Doruk ÖCAL

---

## 1. Problem Definition & Global Scalability
Rapid urbanization and high building density in earthquake-prone metropolitan areas create critical bottlenecks in post-disaster evacuation. While municipal authorities designate official emergency assembly areas, these sites frequently suffer from unequal spatial distribution, insufficient per-capita area capacity (minimum $1.5\text{–}2.5\text{ m}^2/\text{person}$ per international and AFAD standards), and physical accessibility barriers for vulnerable populations (elderly, children, and persons with disabilities). Static maps fail to dynamically match residential building populations with viable assembly areas or evaluate capacity deficits when road segments are blocked by debris.

This project designs a **standardized, city-agnostic PostGIS geospatial information system** capable of being deployed in any earthquake-prone urban region worldwide wherever open spatial layers (e.g., OpenStreetMap) and aggregated demographic datasets are available. Using **Ankara Province, Türkiye** as the comprehensive metropolitan pilot case study, the system models, monitors, and queries building-to-shelter assignments, walking accessibility, and neighborhood-level capacity adequacy.

---

## 2. Linkage to UN Sustainable Development Goals (SDGs)
Because the architecture is transferable across global cities, it directly contributes to **UN SDG 11 (Make cities and human settlements inclusive, safe, resilient and sustainable)** and supports standardized measurement of key SDG indicators:

* **Target 11.5 (Disaster Risk Reduction):** Significantly reduce the number of deaths and people affected by disasters.  
  * *Indicator Contribution:* Quantifies the number of urban residents currently assigned to over-capacity or distant assembly areas, supporting proactive pre-disaster capacity reallocation in any deployed city.
* **Target 11.7 (Universal Access to Safe Public & Green Spaces):** Provide universal access to safe, inclusive, and accessible green and public spaces, particularly for women, children, older persons, and persons with disabilities.  
  * *Indicator Contribution:* Measures the exact share of the urban population living within a safe walking threshold ($\le 500\text{ m}$ or $10\text{ minutes}$) of accessible emergency assembly parks.
* **Target 11.b (Integrated Disaster Risk Management):** Increase the number of cities adopting and implementing integrated policies toward resilience to disasters in line with the Sendai Framework.  
  * *Indicator Contribution:* Generates reproducible, neighborhood-level spatial KPIs (coverage ratio, per-capita $\text{m}^2$ deficit, and road network redundancy) for municipal and civil defense decision-makers globally.

---

## 3. Literature Review (Scopus Integration)
* **Reference:** Kaya, A. Y., et al. (2026). *Assessing the Spatial Suitability and Adequacy of Emergency Assembly Areas for Urban Disaster Resilience Using GIS and the Best–Worst Method (BWM): The Case of Malatya, Türkiye*. **Applied Sciences**, 16(11), 5206 *(Scopus Indexed)*.
* **Key Findings:** Using 9 spatial criteria (building density, population density, slope, distance to roads, fault lines, and buildings), the authors demonstrated that official assembly areas covered only 27.9% of the population and that peripheral neighborhoods experienced walking times exceeding 10–15 minutes. Integrating urban parks significantly improved capacity adequacy, though neighborhood-level spatial inequalities persisted.
* **Integration into System Design:**
  1. The study's dual criteria of **per-capita area capacity** and **walking time/distance thresholds** are implemented as configurable core business rules in our `Assembly_Areas` and `Capacity_Allocations` tables.
  2. To address peripheral deficits across both dense urban cores and outer districts (such as Ankara's metropolitan periphery), our `Assembly_Areas` entity distinguishes between `Official` sites and `Potential_Park` sites (`area_type`).
  3. The debris-safety buffer criterion from surrounding buildings is modeled via PostGIS geodesic buffer/distance constraints (`ST_DWithin` / `ST_Buffer`).

---

## 4. Legal and Ethical Considerations
* **Global Data Privacy Compliance (GDPR & KVKK):** All building-level demographic estimates (total residents and vulnerable population counts) are stored strictly as **anonymized, aggregated building/neighborhood counts**. Zero personally identifiable information (PII) is collected, ensuring full compliance with international privacy regulations such as the EU GDPR and Türkiye's Personal Data Protection Law (KVKK No. 6698).
* **Open Data Licensing & Portability:** To ensure global deployability, spatial base layers (buildings, road segments, parks) rely on OpenStreetMap (OSM) under the **Open Database License (ODbL)**, paired with national statistical agency aggregates (e.g., TÜİK for the Ankara pilot study).
* **Spatial Equity & Algorithmic Fairness:** Accessibility queries incorporate pedestrian path suitability and distance thresholds rather than raw Euclidean distance alone, preventing the marginalization of elderly or mobility-impaired residents.
* **Accountability & Data Currency:** Because inaccurate post-disaster routing carries life-safety risks, dynamic statuses (`Road_Segments.status`, `Assembly_Areas.operational_status`) include mandatory timestamps and role-based access control restricted to authorized emergency operators.
