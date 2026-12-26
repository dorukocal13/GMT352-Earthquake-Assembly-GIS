-- ============================================================================
-- GMT 352 Final Project: Earthquake Assembly Area Spatial Database (W3 Schema)
-- Pilot Study: Ankara Province, Türkiye (City-Agnostic WGS84 / PostGIS Model)
-- ============================================================================

CREATE EXTENSION IF NOT EXISTS postgis;

-- Clean existing tables if re-running
DROP VIEW IF EXISTS vw_sdg11_district_kpis CASCADE;
DROP TABLE IF EXISTS capacity_allocations CASCADE;
DROP TABLE IF EXISTS emergency_services CASCADE;
DROP TABLE IF EXISTS road_segments CASCADE;
DROP TABLE IF EXISTS assembly_areas CASCADE;
DROP TABLE IF EXISTS buildings CASCADE;
DROP TABLE IF EXISTS neighborhoods CASCADE;

-- 1. NEIGHBORHOODS
CREATE TABLE neighborhoods (
    neighborhood_id     SERIAL PRIMARY KEY,
    city_code           VARCHAR(10) NOT NULL DEFAULT 'ANK-06',
    district_name       VARCHAR(100) NOT NULL,
    neighborhood_name   VARCHAR(150) NOT NULL,
    total_population    INTEGER NOT NULL CHECK (total_population > 0),
    vulnerable_ratio    NUMERIC(4,3) NOT NULL CHECK (vulnerable_ratio BETWEEN 0 AND 1),
    geom                GEOMETRY(MultiPolygon, 4326) NOT NULL
);

-- 2. BUILDINGS
CREATE TABLE buildings (
    building_id          SERIAL PRIMARY KEY,
    neighborhood_id      INTEGER NOT NULL REFERENCES neighborhoods(neighborhood_id) ON DELETE RESTRICT,
    osm_id               BIGINT,
    building_type        VARCHAR(50) NOT NULL,
    floor_count          INTEGER NOT NULL CHECK (floor_count >= 1),
    estimated_residents  INTEGER NOT NULL CHECK (estimated_residents >= 0),
    vulnerable_residents INTEGER NOT NULL CHECK (vulnerable_residents >= 0 AND vulnerable_residents <= estimated_residents),
    geom                 GEOMETRY(Polygon, 4326) NOT NULL
);

-- 3. ASSEMBLY AREAS
CREATE TABLE assembly_areas (
    area_id              SERIAL PRIMARY KEY,
    neighborhood_id      INTEGER NOT NULL REFERENCES neighborhoods(neighborhood_id) ON DELETE RESTRICT,
    area_name            VARCHAR(150) NOT NULL,
    area_type            VARCHAR(30) NOT NULL CHECK (area_type IN ('Official', 'Potential_Park')),
    usable_area_m2       NUMERIC(10,2) NOT NULL CHECK (usable_area_m2 > 0),
    unit_area_per_person NUMERIC(4,2) NOT NULL DEFAULT 2.00 CHECK (unit_area_per_person > 0),
    max_capacity         INTEGER GENERATED ALWAYS AS (FLOOR(usable_area_m2 / unit_area_per_person)::INTEGER) STORED,
    current_occupancy    INTEGER NOT NULL DEFAULT 0 CHECK (current_occupancy >= 0),
    has_water            BOOLEAN NOT NULL DEFAULT TRUE,
    has_electricity      BOOLEAN NOT NULL DEFAULT TRUE,
    has_sanitation       BOOLEAN NOT NULL DEFAULT TRUE,
    operational_status   VARCHAR(30) NOT NULL DEFAULT 'Available'
                         CHECK (operational_status IN ('Available', 'Near_Capacity', 'Full', 'Unsafe')),
    last_updated         TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    geom                 GEOMETRY(Polygon, 4326) NOT NULL
);

-- 4. ROAD SEGMENTS
CREATE TABLE road_segments (
    segment_id               SERIAL PRIMARY KEY,
    neighborhood_id          INTEGER NOT NULL REFERENCES neighborhoods(neighborhood_id) ON DELETE RESTRICT,
    osm_way_id               BIGINT,
    road_class               VARCHAR(50) NOT NULL,
    length_m                 NUMERIC(10,2) NOT NULL CHECK (length_m > 0),
    is_pedestrian_accessible BOOLEAN NOT NULL DEFAULT TRUE,
    status                   VARCHAR(30) NOT NULL DEFAULT 'Open'
                             CHECK (status IN ('Open', 'Partially_Blocked', 'Blocked')),
    last_updated             TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    geom                     GEOMETRY(LineString, 4326) NOT NULL
);

-- 5. EMERGENCY SERVICES
CREATE TABLE emergency_services (
    service_id         SERIAL PRIMARY KEY,
    neighborhood_id    INTEGER NOT NULL REFERENCES neighborhoods(neighborhood_id) ON DELETE RESTRICT,
    service_name       VARCHAR(150) NOT NULL,
    service_type       VARCHAR(40) NOT NULL CHECK (service_type IN ('Hospital', 'Fire_Station', 'Civil_Defense')),
    resource_capacity  INTEGER NOT NULL CHECK (resource_capacity > 0),
    operational_status VARCHAR(30) NOT NULL DEFAULT 'Active'
                       CHECK (operational_status IN ('Active', 'Limited', 'Offline')),
    geom               GEOMETRY(Point, 4326) NOT NULL
);

-- 6. CAPACITY ALLOCATIONS
CREATE TABLE capacity_allocations (
    allocation_id      SERIAL PRIMARY KEY,
    building_id        INTEGER NOT NULL REFERENCES buildings(building_id) ON DELETE RESTRICT,
    area_id            INTEGER NOT NULL REFERENCES assembly_areas(area_id) ON DELETE RESTRICT,
    priority_rank      INTEGER NOT NULL CHECK (priority_rank IN (1, 2)),
    assigned_population INTEGER NOT NULL CHECK (assigned_population > 0),
    walking_distance_m NUMERIC(10,2) NOT NULL CHECK (walking_distance_m >= 0),
    estimated_walk_min NUMERIC(6,2) NOT NULL CHECK (estimated_walk_min >= 0),
    allocation_status  VARCHAR(30) NOT NULL DEFAULT 'Active'
                       CHECK (allocation_status IN ('Active', 'Rerouted', 'Invalidated')),
    assigned_at        TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Spatial GiST Indexes (NFR-4)
CREATE INDEX idx_neighborhoods_geom ON neighborhoods USING GIST (geom);
CREATE INDEX idx_buildings_geom     ON buildings USING GIST (geom);
CREATE INDEX idx_assembly_geom      ON assembly_areas USING GIST (geom);
CREATE INDEX idx_roads_geom         ON road_segments USING GIST (geom);
CREATE INDEX idx_services_geom      ON emergency_services USING GIST (geom);

-- Foreign Key & Status B-Tree Indexes
CREATE INDEX idx_buildings_nhood    ON buildings (neighborhood_id);
CREATE INDEX idx_assembly_nhood     ON assembly_areas (neighborhood_id, operational_status);
CREATE INDEX idx_roads_status       ON road_segments (status);
CREATE INDEX idx_alloc_building     ON capacity_allocations (building_id, priority_rank);
CREATE INDEX idx_alloc_area         ON capacity_allocations (area_id, allocation_status);
