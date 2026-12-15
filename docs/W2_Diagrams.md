# W2 Deliverable: Database & System Design Diagrams

## 1. Entity–Relationship (ER) Diagram (6 Entities)
The relational-spatial schema consists of six interconnected entities supporting city-agnostic deployment and PostGIS spatial operations.

```mermaid
erDiagram
    NEIGHBORHOODS ||--o{ BUILDINGS : "contains"
    NEIGHBORHOODS ||--o{ ASSEMBLY_AREAS : "hosts"
    NEIGHBORHOODS ||--o{ ROAD_SEGMENTS : "includes"
    NEIGHBORHOODS ||--o{ EMERGENCY_SERVICES : "served_by"
    BUILDINGS ||--|{ CAPACITY_ALLOCATIONS : "assigned_via"
    ASSEMBLY_AREAS ||--o{ CAPACITY_ALLOCATIONS : "accommodates"

    NEIGHBORHOODS {
        int neighborhood_id PK
        varchar city_code
        varchar district_name
        varchar neighborhood_name
        int total_population
        numeric vulnerable_ratio
        geometry geom "MultiPolygon (4326)"
    }

    BUILDINGS {
        int building_id PK
        int neighborhood_id FK
        bigint osm_id
        varchar building_type
        int floor_count
        int estimated_residents
        int vulnerable_residents
        geometry geom "Polygon (4326)"
    }

    ASSEMBLY_AREAS {
        int area_id PK
        int neighborhood_id FK
        varchar area_name
        varchar area_type "Official | Potential_Park"
        numeric usable_area_m2
        numeric unit_area_per_person
        int max_capacity
        int current_occupancy
        boolean has_water
        boolean has_electricity
        boolean has_sanitation
        varchar operational_status "Available | Near_Capacity | Full | Unsafe"
        timestamp last_updated
        geometry geom "Polygon (4326)"
    }

    ROAD_SEGMENTS {
        int segment_id PK
        int neighborhood_id FK
        bigint osm_way_id
        varchar road_class
        numeric length_m
        boolean is_pedestrian_accessible
        varchar status "Open | Partially_Blocked | Blocked"
        timestamp last_updated
        geometry geom "LineString (4326)"
    }

    EMERGENCY_SERVICES {
        int service_id PK
        int neighborhood_id FK
        varchar service_name
        varchar service_type "Hospital | Fire_Station | Civil_Defense"
        int resource_capacity
        varchar operational_status
        geometry geom "Point (4326)"
    }

    CAPACITY_ALLOCATIONS {
        int allocation_id PK
        int building_id FK
        int area_id FK
        int priority_rank "1=Primary, 2=Backup"
        int assigned_population
        numeric walking_distance_m
        numeric estimated_walk_min
        varchar allocation_status "Active | Rerouted | Invalidated"
        timestamp assigned_at
    }
