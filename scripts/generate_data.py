import json
import math
import os
import random
import urllib.parse
import urllib.request

random.seed(352)  # Reproducible dataset for GMT 352

# Real Ankara Districts with approximate WGS84 centers & TÜİK-informed population scales
ANKARA_DISTRICTS = [
    ("Cankaya", 32.8597, 39.9208, 940000),
    ("Yenimahalle", 32.7850, 39.9650, 705000),
    ("Kecioren", 32.8630, 39.9980, 930000),
    ("Mamak", 32.9200, 39.9250, 680000),
    ("Etimesgut", 32.6600, 39.9550, 615000),
    ("Sincan", 32.5800, 39.9700, 575000),
    ("Altindag", 32.8650, 39.9450, 415000),
    ("Golbasi", 32.8050, 39.7900, 155000),
    ("Pursaklar", 32.9000, 40.0380, 165000),
    ("Polatli", 32.1450, 39.5800, 130000),
    ("Cubuk", 33.0300, 40.2380, 96000),
    ("Kahramankazan", 32.6830, 40.2050, 60000),
]

REAL_NEIGHBORHOOD_PREFIXES = [
    "Bahcelievler", "Emek", "Ayranci", "Kizilay", "Yildizevler", "Dikmen", "Oran", "Cukurambar",
    "Balgat", "Mutlukent", "Umitkoy", "Cayyolu", "Yasamkent", "Batikent", "Demetevler", "Ostim",
    "Eryaman", "Elvankent", "Baglica", "Etlik", "Incirli", "Subayevleri", "Aktepe", "Abidinpasa",
    "Natoyolu", "Kusunlar", "Aydinlikevler", "Ulus", "Bahcelerustu", "Incek", "Karşıyaka", "Saray"
]


def fetch_real_osm_ankara():
    """Fetch a real sample of parks, buildings, roads, and emergency services in Ankara via Overpass API."""
    overpass_url = "https://overpass-api.de/api/interpreter"
    query = """
    [out:json][timeout:15];
    (
      way["leisure"="park"](39.905,32.825,39.935,32.875);
      way["building"~"residential|apartments"](39.910,32.835,39.925,32.860);
      way["highway"~"residential|secondary|tertiary|footway"](39.910,32.835,39.925,32.860);
      node["amenity"~"hospital|fire_station"](39.880,32.750,39.980,32.920);
    );
    out body geom 120;
    """
    osm_data = {"parks": [], "buildings": [], "roads": [], "services": []}
    try:
        req = urllib.request.Request(
            overpass_url,
            data=urllib.parse.urlencode({"data": query}).encode("utf-8"),
            headers={"User-Agent": "GMT352-Hacettepe-GIS-Project/1.0"}
        )
        with urllib.request.urlopen(req, timeout=18) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            for el in raw.get("elements", []):
                tags = el.get("tags", {})
                geom = el.get("geometry", [])
                if el["type"] == "node" and tags.get("amenity") in ("hospital", "fire_station"):
                    osm_data["services"].append({
                        "osm_id": el["id"],
                        "name": tags.get("name", f"Ankara {tags['amenity'].title()}"),
                        "type": "Hospital" if tags["amenity"] == "hospital" else "Fire_Station",
                        "lon": el["lon"],
                        "lat": el["lat"],
                    })
                elif el["type"] == "way" and len(geom) >= 2:
                    coords = [(pt["lon"], pt["lat"]) for pt in geom]
                    if "leisure" in tags and len(coords) >= 4:
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])
                        osm_data["parks"].append({
                            "osm_id": el["id"],
                            "name": tags.get("name", f"OSM Park #{el['id']}"),
                            "coords": coords,
                        })
                    elif "building" in tags and len(coords) >= 4:
                        if coords[0] != coords[-1]:
                            coords.append(coords[0])
                        osm_data["buildings"].append({
                            "osm_id": el["id"],
                            "floors": int(tags.get("building:levels", random.randint(3, 10))),
                            "coords": coords,
                        })
                    elif "highway" in tags:
                        osm_data["roads"].append({
                            "osm_id": el["id"],
                            "road_class": tags["highway"],
                            "coords": coords,
                        })
        print(f"[OSM] Fetched real features: {len(osm_data['parks'])} parks, "
              f"{len(osm_data['buildings'])} buildings, {len(osm_data['roads'])} roads, "
              f"{len(osm_data['services'])} services.")
    except Exception as exc:
        print(f"[OSM] Live fetch skipped ({exc}); proceeding with anchored Ankara spatial dataset.")
    return osm_data


def esc(val: str) -> str:
    return val.replace("'", "''")


def rect_polygon_wkt(lon: float, lat: float, dlon: float, dlat: float, multi: bool = False) -> str:
    ring = (
        f"({lon - dlon:.6f} {lat - dlat:.6f}, "
        f"{lon + dlon:.6f} {lat - dlat:.6f}, "
        f"{lon + dlon:.6f} {lat + dlat:.6f}, "
        f"{lon - dlon:.6f} {lat + dlat:.6f}, "
        f"{lon - dlon:.6f} {lat - dlat:.6f})"
    )
    if multi:
        return f"ST_GeomFromText('MULTIPOLYGON(({ring}))', 4326)"
    return f"ST_GeomFromText('POLYGON({ring})', 4326)"


def coords_to_polygon_wkt(coords) -> str:
    pts = ", ".join(f"{lon:.6f} {lat:.6f}" for lon, lat in coords)
    return f"ST_GeomFromText('POLYGON(({pts}))', 4326)"


def coords_to_line_wkt(coords) -> str:
    pts = ", ".join(f"{lon:.6f} {lat:.6f}" for lon, lat in coords)
    return f"ST_GeomFromText('LINESTRING({pts})', 4326)"


def haversine_m(lon1, lat1, lon2, lat2) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a))


def main():
    os.makedirs("sql", exist_ok=True)
    osm = fetch_real_osm_ankara()

    lines = [
        "-- ============================================================================",
        "-- GMT 352 W3 Seed Data: >= 220 Records Per Table (Ankara Pilot + Real OSM)",
        "-- ============================================================================",
        "BEGIN;\n",
    ]

    # 1. NEIGHBORHOODS (240 records across 12 real Ankara districts)
    neighborhoods = []
    nhood_id = 1
    for d_idx, (district, d_lon, d_lat, d_pop) in enumerate(ANKARA_DISTRICTS):
        for k in range(20):  # 12 * 20 = 240 neighborhoods
            row_offset = (k // 5) - 1.5
            col_offset = (k % 5) - 2.0
            c_lon = d_lon + col_offset * 0.012
            c_lat = d_lat + row_offset * 0.009
            base_name = REAL_NEIGHBORHOOD_PREFIXES[(d_idx * 7 + k) % len(REAL_NEIGHBORHOOD_PREFIXES)]
            n_name = f"{base_name} Mah. ({district}-{k+1:02d})"
            pop = max(1200, int((d_pop / 20.0) * random.uniform(0.45, 1.45)))
            vuln_ratio = round(random.uniform(0.140, 0.340), 3)
            geom_sql = rect_polygon_wkt(c_lon, c_lat, 0.0055, 0.0042, multi=True)
            neighborhoods.append((nhood_id, district, n_name, c_lon, c_lat, pop, vuln_ratio))
            lines.append(
                f"INSERT INTO neighborhoods (neighborhood_id, city_code, district_name, neighborhood_name, "
                f"total_population, vulnerable_ratio, geom) VALUES "
                f"({nhood_id}, 'ANK-06', '{esc(district)}', '{esc(n_name)}', {pop}, {vuln_ratio}, {geom_sql});"
            )
            nhood_id += 1

    lines.append(f"\nSELECT setval('neighborhoods_neighborhood_id_seq', {nhood_id - 1});\n")

    # 2. BUILDINGS (260 records: real OSM buildings + spatially anchored Ankara buildings)
    buildings = []
    b_id = 1
    for osm_b in osm["buildings"][:60]:
        lon0, lat0 = osm_b["coords"][0]
        nh_id = 1  # Cankaya core
        residents = osm_b["floors"] * random.randint(8, 16)
        vuln = int(residents * random.uniform(0.15, 0.32))
        buildings.append((b_id, nh_id, lon0, lat0, residents))
        lines.append(
            f"INSERT INTO buildings (building_id, neighborhood_id, osm_id, building_type, floor_count, "
            f"estimated_residents, vulnerable_residents, geom) VALUES "
            f"({b_id}, {nh_id}, {osm_b['osm_id']}, 'Residential_Apartment', {osm_b['floors']}, "
            f"{residents}, {vuln}, {coords_to_polygon_wkt(osm_b['coords'])});"
        )
        b_id += 1

    b_types = ["Residential_Apartment", "Multi_Story_Housing", "Mixed_Use_Residential", "Public_Housing"]
    while b_id <= 260:
        nh = neighborhoods[(b_id - 1) % len(neighborhoods)]
        nh_id, _, _, n_lon, n_lat, _, v_ratio = nh
        lon = n_lon + random.uniform(-0.0038, 0.0038)
        lat = n_lat + random.uniform(-0.0028, 0.0028)
        floors = random.choice([3, 4, 5, 6, 8, 10, 12])
        residents = floors * random.randint(6, 14)
        vuln = min(residents, int(residents * v_ratio * random.uniform(0.8, 1.3)))
        osm_mock = 400000000 + b_id
        geom_sql = rect_polygon_wkt(lon, lat, 0.00018, 0.00014, multi=False)
        buildings.append((b_id, nh_id, lon, lat, residents))
        lines.append(
            f"INSERT INTO buildings (building_id, neighborhood_id, osm_id, building_type, floor_count, "
            f"estimated_residents, vulnerable_residents, geom) VALUES "
            f"({b_id}, {nh_id}, {osm_mock}, '{random.choice(b_types)}', {floors}, "
            f"{residents}, {vuln}, {geom_sql});"
        )
        b_id += 1

    lines.append(f"\nSELECT setval('buildings_building_id_seq', {b_id - 1});\n")

    # 3. ASSEMBLY AREAS (240 records: real OSM parks + Official & Potential_Park areas)
    areas = []
    a_id = 1
    for osm_p in osm["parks"][:50]:
        lon0, lat0 = osm_p["coords"][0]
        usable_m2 = round(random.uniform(2200, 14500), 2)
        max_cap = int(usable_m2 // 2.0)
        occ = int(max_cap * random.uniform(0.10, 0.75))
        areas.append((a_id, 1, lon0, lat0, max_cap, occ, "Available"))
        lines.append(
            f"INSERT INTO assembly_areas (area_id, neighborhood_id, area_name, area_type, usable_area_m2, "
            f"unit_area_per_person, current_occupancy, has_water, has_electricity, has_sanitation, "
            f"operational_status, geom) VALUES "
            f"({a_id}, 1, '{esc(osm_p['name'])}', 'Official', {usable_m2}, 2.00, {occ}, "
            f"TRUE, TRUE, TRUE, 'Available', {coords_to_polygon_wkt(osm_p['coords'])});"
        )
        a_id += 1

    while a_id <= 240:
        nh = neighborhoods[(a_id - 1) % len(neighborhoods)]
        nh_id, district, n_name, n_lon, n_lat, _, _ = nh
        lon = n_lon + random.uniform(-0.0032, 0.0032)
        lat = n_lat + random.uniform(-0.0024, 0.0024)
        a_type = "Official" if a_id % 3 != 0 else "Potential_Park"
        usable_m2 = round(random.uniform(1400, 12000), 2)
        max_cap = int(usable_m2 // 2.0)

        # Create realistic status distribution for queries
        if a_id % 19 == 0:
            status = "Unsafe"
            occ = 0
        elif a_id % 11 == 0:
            status = "Full"
            occ = max_cap
        elif a_id % 6 == 0:
            status = "Near_Capacity"
            occ = int(max_cap * 0.90)
        else:
            status = "Available"
            occ = int(max_cap * random.uniform(0.15, 0.65))

        area_label = f"{district} Toplanma Alani #{a_id}" if a_type == "Official" else f"{district} Potansiyel Park #{a_id}"
        geom_sql = rect_polygon_wkt(lon, lat, 0.00045, 0.00035, multi=False)
        areas.append((a_id, nh_id, lon, lat, max_cap, occ, status))
        lines.append(
            f"INSERT INTO assembly_areas (area_id, neighborhood_id, area_name, area_type, usable_area_m2, "
            f"unit_area_per_person, current_occupancy, has_water, has_electricity, has_sanitation, "
            f"operational_status, geom) VALUES "
            f"({a_id}, {nh_id}, '{esc(area_label)}', '{a_type}', {usable_m2}, 2.00, {occ}, "
            f"{'TRUE' if a_type == 'Official' else 'FALSE'}, TRUE, {'TRUE' if a_id % 4 != 0 else 'FALSE'}, "
            f"'{status}', {geom_sql});"
        )
        a_id += 1

    lines.append(f"\nSELECT setval('assembly_areas_area_id_seq', {a_id - 1});\n")

    # 4. ROAD SEGMENTS (250 records)
    r_id = 1
    for osm_r in osm["roads"][:60]:
        c = osm_r["coords"]
        dist_m = max(25.0, round(haversine_m(c[0][0], c[0][1], c[-1][0], c[-1][1]), 2))
        status = "Blocked" if r_id % 14 == 0 else "Open"
        lines.append(
            f"INSERT INTO road_segments (segment_id, neighborhood_id, osm_way_id, road_class, length_m, "
            f"is_pedestrian_accessible, status, geom) VALUES "
            f"({r_id}, 1, {osm_r['osm_id']}, '{esc(osm_r['road_class'])}', {dist_m}, TRUE, "
            f"'{status}', {coords_to_line_wkt(c)});"
        )
        r_id += 1

    road_classes = ["residential", "tertiary", "secondary", "footway", "pedestrian"]
    while r_id <= 250:
        b = buildings[(r_id - 1) % len(buildings)]
        a = areas[(r_id - 1) % len(areas)]
        _, nh_id, b_lon, b_lat, _ = b
        _, _, a_lon, a_lat, _, _, _ = a
        mid_lon = (b_lon + a_lon) / 2.0 + random.uniform(-0.0002, 0.0002)
        mid_lat = (b_lat + a_lat) / 2.0 + random.uniform(-0.0002, 0.0002)
        length_m = max(35.0, round(haversine_m(b_lon, b_lat, a_lon, a_lat), 2))
        if r_id % 12 == 0:
            r_status = "Blocked"
        elif r_id % 9 == 0:
            r_status = "Partially_Blocked"
        else:
            r_status = "Open"
        line_sql = coords_to_line_wkt([(b_lon, b_lat), (mid_lon, mid_lat), (a_lon, a_lat)])
        lines.append(
            f"INSERT INTO road_segments (segment_id, neighborhood_id, osm_way_id, road_class, length_m, "
            f"is_pedestrian_accessible, status, geom) VALUES "
            f"({r_id}, {nh_id}, {700000000 + r_id}, '{random.choice(road_classes)}', {length_m}, "
            f"{'TRUE' if r_id % 15 != 0 else 'FALSE'}, '{r_status}', {line_sql});"
        )
        r_id += 1

    lines.append(f"\nSELECT setval('road_segments_segment_id_seq', {r_id - 1});\n")

    # 5. EMERGENCY SERVICES (220 records)
    s_id = 1
    for osm_s in osm["services"][:40]:
        lines.append(
            f"INSERT INTO emergency_services (service_id, neighborhood_id, service_name, service_type, "
            f"resource_capacity, operational_status, geom) VALUES "
            f"({s_id}, 1, '{esc(osm_s['name'])}', '{osm_s['type']}', {random.randint(80, 450)}, "
            f"'Active', ST_GeomFromText('POINT({osm_s['lon']:.6f} {osm_s['lat']:.6f})', 4326));"
        )
        s_id += 1

    s_types = ["Hospital", "Fire_Station", "Civil_Defense"]
    while s_id <= 220:
        nh = neighborhoods[(s_id - 1) % len(neighborhoods)]
        nh_id, district, _, n_lon, n_lat, _, _ = nh
        lon = n_lon + random.uniform(-0.0045, 0.0045)
        lat = n_lat + random.uniform(-0.0035, 0.0035)
        stype = s_types[s_id % len(s_types)]
        sname = f"{district} {stype.replace('_', ' ')} Unit #{s_id}"
        op_stat = "Active" if s_id % 13 != 0 else "Limited"
        lines.append(
            f"INSERT INTO emergency_services (service_id, neighborhood_id, service_name, service_type, "
            f"resource_capacity, operational_status, geom) VALUES "
            f"({s_id}, {nh_id}, '{esc(sname)}', '{stype}', {random.randint(40, 350)}, "
            f"'{op_stat}', ST_GeomFromText('POINT({lon:.6f} {lat:.6f})', 4326));"
        )
        s_id += 1

    lines.append(f"\nSELECT setval('emergency_services_service_id_seq', {s_id - 1});\n")

    # 6. CAPACITY ALLOCATIONS (300 records: Primary rank=1 & Backup rank=2 assignments)
    alloc_id = 1
    for idx, b in enumerate(buildings[:200]):
        b_id_val, _, b_lon, b_lat, residents = b
        # Find 2 closest assembly areas
        sorted_areas = sorted(
            areas,
            key=lambda a: haversine_m(b_lon, b_lat, a[2], a[3])
        )
        primary_a = sorted_areas[0]
        dist1 = round(haversine_m(b_lon, b_lat, primary_a[2], primary_a[3]) * 1.25, 2)  # walking factor
        walk1 = round(dist1 / 75.0, 2)  # ~4.5 km/h pedestrian speed
        a_stat = "Invalidated" if primary_a[6] == "Unsafe" else "Active"
        lines.append(
            f"INSERT INTO capacity_allocations (allocation_id, building_id, area_id, priority_rank, "
            f"assigned_population, walking_distance_m, estimated_walk_min, allocation_status) VALUES "
            f"({alloc_id}, {b_id_val}, {primary_a[0]}, 1, {max(1, residents)}, {dist1}, {walk1}, '{a_stat}');"
        )
        alloc_id += 1

        if idx < 100:  # Add 100 backup allocations -> total 300 rows
            backup_a = sorted_areas[1]
            dist2 = round(haversine_m(b_lon, b_lat, backup_a[2], backup_a[3]) * 1.25, 2)
            walk2 = round(dist2 / 75.0, 2)
            lines.append(
                f"INSERT INTO capacity_allocations (allocation_id, building_id, area_id, priority_rank, "
                f"assigned_population, walking_distance_m, estimated_walk_min, allocation_status) VALUES "
                f"({alloc_id}, {b_id_val}, {backup_a[0]}, 2, {max(1, residents)}, {dist2}, {walk2}, 'Active');"
            )
            alloc_id += 1

    lines.append(f"\nSELECT setval('capacity_allocations_allocation_id_seq', {alloc_id - 1});\n")
    lines.append("COMMIT;\n")

    out_path = os.path.join("sql", "02_seed_data.sql")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"[SUCCESS] Generated {out_path} with:")
    print(f"  - neighborhoods:        {nhood_id - 1} rows")
    print(f"  - buildings:            {b_id - 1} rows")
    print(f"  - assembly_areas:       {a_id - 1} rows")
    print(f"  - road_segments:        {r_id - 1} rows")
    print(f"  - emergency_services:   {s_id - 1} rows")
    print(f"  - capacity_allocations: {alloc_id - 1} rows")


if __name__ == "__main__":
    main()
