# Overpass API Query: Nationwide Fuel Outlet Extraction

*For Manual Task M4: Exhaustive extraction of retail petrol, diesel, and CNG filling stations across India.*

## Instructions
1. Open [overpass-turbo.eu](https://overpass-turbo.eu/) in your web browser.
2. Paste the Overpass QL query below into the query editor.
3. Click **Run** (extraction typically completes in 20–45 seconds).
4. Click **Export** -> **Download as GeoJSON**.
5. Save the file to `data/raw/EV-Roads/fuel/india_fuel_stations.geojson`.

---

```overpassql
[out:json][timeout:180];
// Fetch India bounding geometry
area["ISO3166-1"="IN"][admin_level=2]->.india;

(
  node["amenity"="fuel"](area.india);
  way["amenity"="fuel"](area.india);
  relation["amenity"="fuel"](area.india);
);

out center tags;
```

---

## Attribute Schema Expected
- `brand` / `operator`: IOCL, BPCL, HPCL, Shell, Nayara Energy, Reliance / Jio-bp.
- `fuel:cng`: yes / no
- `fuel:electricity`: yes / no (existing charger on-site)
- `geometry`: Point (WGS 84 / EPSG:4326)
