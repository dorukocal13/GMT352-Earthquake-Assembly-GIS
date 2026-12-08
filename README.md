# Spatial Capacity and Accessibility Management System for Urban Earthquake Assembly Areas (Case Study: Çankaya, Ankara)

**Course:** GMT 352 – Geographical Information Systems (Hacettepe University)  
**Instructor:** Doç. Dr. Berk Anbaroğlu  
**Student:** Doruk ÖCAL
---

## 1. Problem Definition
Rapid urbanization and high building density in earthquake-prone metropolitan districts create critical bottlenecks in post-disaster evacuation. While municipal authorities designate official emergency assembly areas, these sites frequently suffer from unequal spatial distribution, insufficient per-capita area capacity (minimum $1.5\text{–}2.5\text{ m}^2/\text{person}$ per AFAD standards), and physical accessibility barriers for vulnerable populations (elderly, children, and persons with disabilities). Static maps fail to dynamically match residential building populations with the nearest viable assembly area or evaluate capacity deficits when road segments are blocked by debris. This project designs a PostGIS-backed geospatial information system to model, monitor, and query building-to-shelter assignments, walking accessibility, and neighborhood-level capacity adequacy in Çankaya, Ankara.

---

## 2. Linkage to UN Sustainable Development Goals (SDGs)
This system directly contributes to **UN SDG 11 (Make cities and human settlements inclusive, safe, resilient and sustainable)** and supports the measurement of key SDG indicators:

* **Target 11.5 (Disaster Risk Reduction):** Significantly reduce the number of deaths and people affected by disasters.  
  * *Indicator Contribution:* Quantifies the number of residents currently assigned to over-capacity or distant assembly areas, supporting proactive pre-disaster capacity reallocation.
* **Target 11.7 (Universal Access to Safe Public & Green Spaces):** Provide universal access to safe, inclusive, and accessible green and public spaces, particularly for women, children, older persons, and persons with disabilities.  
  * *Indicator Contribution:* Measures the exact share of the urban population living within a safe walking threshold ($\le 500\text{ m}$ or $10\text{ minutes}$) of accessible emergency assembly parks.
* **Target 11.b (Integrated Disaster Risk Management):** Increase the number of cities adopting and implementing integrated policies toward resilience to disasters in line with the Sendai Framework.  
  * *Indicator Contribution:* Generates neighborhood-level spatial KPIs (coverage ratio, per-capita $\text{m}^2$ deficit, and road network redundancy) for municipal decision-makers.

---

## 3. Literature Review (Scopus Integration)
* **Reference:** Kaya, A. Y., et al. (2026). *Assessing the Spatial Suitability and Adequacy of Emergency Assembly Areas for Urban Disaster Resilience Using GIS and the Best–Worst Method (BWM): The Case of Malatya, Türkiye*. **Applied Sciences**, 16(11), 5206 *(Scopus Indexed)*.
* **Key Findings:** Using 9 spatial criteria (building density, population density, slope, distance to roads, fault lines, and buildings), the authors demonstrated that official assembly areas covered only 27.9% of the population and that peripheral neighborhoods experienced walking times exceeding 10–15 minutes. Integrating urban parks significantly improved capacity adequacy, though neighborhood-level spatial inequalities persisted.
* **Integration into System Design:**
  1. The study's dual criteria of **per-capita area capacity** and **walking time/distance thresholds** are implemented as core business rules in our `Assembly_Areas` and `Capacity_Allocations` database tables.
  2. To address peripheral deficits highlighted in the paper, our `Assembly_Areas` entity distinguishes between `Official` sites and `Potential_Park` sites (`area_type`).
  3. The debris-safety buffer criterion from surrounding buildings is modeled via PostGIS buffer/distance constraints (`ST_DWithin` / `ST_Buffer`).

---

## 4. Legal and Ethical Considerations
* **Data Privacy & KVKK Compliance:** All building-level demographic estimates (such as total residents and vulnerable population counts) are stored strictly as **anonymized, aggregated building/neighborhood counts**. No personally identifiable information (PII) is collected or stored, ensuring full compliance with Türkiye's Personal Data Protection Law (KVKK No. 6698).
* **Open Data Licensing:** Spatial base layers (buildings, road segments, parks) derived from OpenStreetMap (OSM) are used with proper attribution under the **Open Database License (ODbL)**, alongside publicly available statistical aggregates from TÜİK.
* **Spatial Equity & Algorithmic Fairness:** Accessibility queries incorporate pedestrian path suitability and distance thresholds rather than raw Euclidean distance alone, preventing the marginalization of elderly or mobility-impaired residents.
* **Accountability & Data Currency:** Because inaccurate post-disaster routing carries life-safety risks, dynamic statuses (`Road_Segments.status`, `Assembly_Areas.operational_status`) include mandatory timestamps and role-based access control restricted to authorized emergency operators.
