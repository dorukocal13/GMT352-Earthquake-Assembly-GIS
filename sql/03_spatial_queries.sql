-- ============================================================================
-- GMT 352 W3: Spatial Queries Supporting Use-Cases & UN SDG 11 Indicators
-- ============================================================================

-- 0. VERIFICATION QUERY: Confirm >= 200 rows in every table (Rubric Check)
SELECT 'neighborhoods' AS table_name, COUNT(*) AS row_count FROM neighborhoods
UNION ALL SELECT 'buildings', COUNT(*) FROM buildings
UNION ALL SELECT 'assembly_areas', COUNT(*) FROM assembly_areas
UNION ALL SELECT 'road_segments', COUNT(*) FROM road_segments
UNION ALL SELECT 'emergency_services', COUNT(*) FROM emergency_services
UNION ALL SELECT 'capacity_allocations', COUNT(*) FROM capacity_allocations;


-- ----------------------------------------------------------------------------
-- QUERY 1 (UN SDG 11.5 & FR-4): District Capacity Adequacy & Potential Park Impact
-- Evaluates whether Official capacity meets total building population, and how
-- much deficit is resolved by activating 'Potential_Park' sites (Kaya et al., 2026).
-- ----------------------------------------------------------------------------
WITH b_agg AS (
    SELECT
        neighborhood_id,
        COUNT(*) AS total_buildings,
        SUM(estimated_residents) AS building_population
    FROM buildings
    GROUP BY neighborhood_id
),
a_agg AS (
    SELECT
        neighborhood_id,
        SUM(CASE WHEN area_type = 'Official' AND operational_status != 'Unsafe'
                 THEN max_capacity ELSE 0 END) AS official_capacity,
        SUM(CASE WHEN operational_status != 'Unsafe'
                 THEN max_capacity ELSE 0 END) AS total_with_potential_parks
    FROM assembly_areas
    GROUP BY neighborhood_id
)
SELECT
    n.district_name,
    COALESCE(SUM(b.total_buildings), 0) AS total_buildings,
    COALESCE(SUM(b.building_population), 0) AS building_population,
    COALESCE(SUM(a.official_capacity), 0) AS official_capacity,
    COALESCE(SUM(a.total_with_potential_parks), 0) AS total_with_potential_parks,
    COALESCE(SUM(a.total_with_potential_parks), 0) - COALESCE(SUM(b.building_population), 0) AS net_capacity_balance
FROM neighborhoods n
LEFT JOIN b_agg b ON b.neighborhood_id = n.neighborhood_id
LEFT JOIN a_agg a ON a.neighborhood_id = n.neighborhood_id
GROUP BY n.district_name
ORDER BY net_capacity_balance ASC;


-- ----------------------------------------------------------------------------
-- QUERY 2 (UN SDG 11.7 & FR-3): Safe Walking Accessibility (<= 500m) for Vulnerable Residents
-- Measures the share of total and vulnerable populations within 500m geodesic
-- distance of an operational ('Available' or 'Near_Capacity') assembly area.
-- ----------------------------------------------------------------------------
WITH accessible_buildings AS (
    SELECT DISTINCT
        b.building_id,
        b.neighborhood_id,
        b.estimated_residents,
        b.vulnerable_residents
    FROM buildings b
    JOIN assembly_areas a
      ON ST_DWithin(b.geom::geography, a.geom::geography, 500)
    WHERE a.operational_status IN ('Available', 'Near_Capacity')
)
SELECT
    n.district_name,
    SUM(b.estimated_residents) AS total_residents,
    COALESCE(SUM(ab.estimated_residents), 0) AS covered_residents_500m,
    ROUND(100.0 * COALESCE(SUM(ab.estimated_residents), 0) / NULLIF(SUM(b.estimated_residents), 0), 2) AS sdg_11_7_coverage_pct,
    SUM(b.vulnerable_residents) AS total_vulnerable,
    COALESCE(SUM(ab.vulnerable_residents), 0) AS covered_vulnerable_500m
FROM neighborhoods n
JOIN buildings b ON b.neighborhood_id = n.neighborhood_id
LEFT JOIN accessible_buildings ab ON ab.building_id = b.building_id
GROUP BY n.district_name
ORDER BY sdg_11_7_coverage_pct ASC;


-- ----------------------------------------------------------------------------
-- QUERY 3 (Scopus Debris-Safety Buffer & FR-2): High-Rise Collapse Risk Check (< 15m)
-- Identifies assembly areas located within 15 meters of buildings >= 5 floors,
-- applying the structural collapse clearance rule from Kaya et al. (2026).
-- ----------------------------------------------------------------------------
SELECT
    a.area_id,
    a.area_name,
    a.area_type,
    n.district_name,
    b.building_id AS adjacent_highrise_id,
    b.floor_count,
    ROUND(ST_Distance(a.geom::geography, b.geom::geography)::NUMERIC, 2) AS clearance_distance_m
FROM assembly_areas a
JOIN neighborhoods n ON a.neighborhood_id = n.neighborhood_id
JOIN buildings b
  ON ST_DWithin(a.geom::geography, b.geom::geography, 15)
WHERE b.floor_count >= 5
ORDER BY clearance_distance_m ASC;


-- ----------------------------------------------------------------------------
-- QUERY 4 (Dynamic EOC Rerouting & FR-4): Rerouting Buildings Affected by
-- Blocked Roads or Unsafe Shelters to Nearest Available Backup Area
-- ----------------------------------------------------------------------------
WITH disrupted_allocations AS (
    SELECT DISTINCT
        ca.allocation_id,
        ca.building_id,
        ca.area_id AS disrupted_area_id,
        ca.assigned_population,
        CASE
            WHEN a.operational_status IN ('Unsafe', 'Full') THEN 'Shelter_' || a.operational_status
            ELSE 'Road_Blocked'
        END AS disruption_reason
    FROM capacity_allocations ca
    JOIN assembly_areas a ON ca.area_id = a.area_id
    LEFT JOIN road_segments r
      ON r.neighborhood_id = a.neighborhood_id AND r.status = 'Blocked'
    WHERE ca.priority_rank = 1
      AND (a.operational_status IN ('Unsafe', 'Full') OR r.segment_id IS NOT NULL)
)
SELECT
    d.allocation_id,
    d.building_id,
    d.disruption_reason,
    d.assigned_population,
    backup.area_id AS recommended_backup_area_id,
    backup.area_name AS recommended_backup_name,
    ROUND(ST_Distance(b.geom::geography, backup.geom::geography)::NUMERIC, 2) AS backup_distance_m,
    (backup.max_capacity - backup.current_occupancy) AS backup_remaining_capacity
FROM disrupted_allocations d
JOIN buildings b ON d.building_id = b.building_id
CROSS JOIN LATERAL (
    SELECT a2.area_id, a2.area_name, a2.max_capacity, a2.current_occupancy, a2.geom
    FROM assembly_areas a2
    WHERE a2.area_id != d.disrupted_area_id
      AND a2.operational_status = 'Available'
      AND (a2.max_capacity - a2.current_occupancy) >= d.assigned_population
    ORDER BY b.geom::geography <-> a2.geom::geography
    LIMIT 1
) backup
LIMIT 20;


-- ----------------------------------------------------------------------------
-- QUERY 5 (Emergency Medical & Fire Response): Nearest Active Hospital & Fire
-- Station to Each Official Assembly Area (Lateral Nearest-Neighbor Spatial Join)
-- ----------------------------------------------------------------------------
SELECT
    a.area_id,
    a.area_name,
    n.district_name,
    hosp.service_name AS nearest_hospital,
    ROUND(ST_Distance(a.geom::geography, hosp.geom::geography)::NUMERIC, 2) AS dist_to_hospital_m,
    fire.service_name AS nearest_fire_station,
    ROUND(ST_Distance(a.geom::geography, fire.geom::geography)::NUMERIC, 2) AS dist_to_fire_station_m
FROM assembly_areas a
JOIN neighborhoods n ON a.neighborhood_id = n.neighborhood_id
CROSS JOIN LATERAL (
    SELECT service_name, geom
    FROM emergency_services
    WHERE service_type = 'Hospital' AND operational_status = 'Active'
    ORDER BY a.geom::geography <-> geom::geography
    LIMIT 1
) hosp
CROSS JOIN LATERAL (
    SELECT service_name, geom
    FROM emergency_services
    WHERE service_type = 'Fire_Station' AND operational_status = 'Active'
    ORDER BY a.geom::geography <-> geom::geography
    LIMIT 1
) fire
WHERE a.area_type = 'Official'
ORDER BY dist_to_hospital_m DESC
LIMIT 20;


-- ----------------------------------------------------------------------------
-- QUERY 6 (UN SDG 11.b Decision-Support View): District-Level Spatial KPIs
-- Reusable view for QGIS cartographic visualization & municipal reporting
-- ----------------------------------------------------------------------------
DROP VIEW IF EXISTS vw_sdg11_district_kpis;

CREATE VIEW vw_sdg11_district_kpis AS
WITH a_agg AS (
    SELECT
        neighborhood_id,
        COUNT(*) AS assembly_site_count,
        SUM(max_capacity) AS total_shelter_capacity,
        SUM(usable_area_m2) AS total_usable_area_m2
    FROM assembly_areas
    GROUP BY neighborhood_id
),
r_agg AS (
    SELECT
        neighborhood_id,
        COUNT(*) FILTER (WHERE status = 'Blocked') AS blocked_road_segments
    FROM road_segments
    GROUP BY neighborhood_id
)
SELECT
    n.district_name,
    COUNT(*) AS neighborhood_count,
    SUM(n.total_population) AS census_population,
    COALESCE(SUM(a.assembly_site_count), 0)::BIGINT AS total_assembly_sites,
    COALESCE(SUM(a.total_shelter_capacity), 0)::BIGINT AS total_shelter_capacity,
    ROUND(COALESCE(SUM(a.total_usable_area_m2), 0) / NULLIF(SUM(n.total_population), 0), 3) AS sqm_per_capita,
    COALESCE(SUM(r.blocked_road_segments), 0)::BIGINT AS blocked_road_segments
FROM neighborhoods n
LEFT JOIN a_agg a ON a.neighborhood_id = n.neighborhood_id
LEFT JOIN r_agg r ON r.neighborhood_id = n.neighborhood_id
GROUP BY n.district_name;

SELECT * FROM vw_sdg11_district_kpis ORDER BY sqm_per_capita ASC;