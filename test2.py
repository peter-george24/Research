"""
Chicago Street Crash Map Generator
====================================
Reads a road-centerline CSV and a crash CSV, matches each crash to the nearest
street, totals crashes per street, and outputs a single interactive HTML map:

  - Every street is colored by its TOTAL crash count (hover to see the number
    and street name).
  - Every individual crash is plotted as a tiny black dot.

HOW TO RUN
----------
1. Install dependencies (one time):
       pip install pandas geopandas shapely folium branca

2. Edit the CONFIG block below:
       - Set CRASH_CSV / ROAD_CSV to your file paths.
       - If auto-detect (see below) picks the wrong columns, set the
         *_COL variables explicitly.

3. Run:
       python chicago_crash_map.py

4. The script will create a standalone HTML file named chicago_crash_map.html.
   Open that file in any browser.

HOW COLUMN DETECTION WORKS
---------------------------
This script tries to auto-detect the relevant columns in each file
(latitude/longitude or WKT geometry, and street name) by scanning column
names for common keywords. It prints what it detected before doing any
heavy work, so you can Ctrl+C and fix the CONFIG block if it guessed wrong.
"""

import sys
import pandas as pd
import geopandas as gpd
from shapely import wkt
from shapely.geometry import Point
import folium
from folium.plugins import FastMarkerCluster
import branca.colormap as cm

# ============================== CONFIG ================================
CRASH_CSV = "crashDataset.csv"
ROAD_CSV = "chicagoRoadData.csv"
OUTPUT_HTML = "chicago_crash_map.html"

CRASH_LAT_COL = None
CRASH_LON_COL = None
CRASH_LOCATION_WKT_COL = None
CRASH_STREET_COL = None

ROAD_GEOM_COL = None
ROAD_STREET_COL = None

MAX_MATCH_DISTANCE_METERS = 35
DOT_SAMPLE_FRACTION = 0.05
MAX_DOT_POINTS = 12000
PROJECTED_CRS = "EPSG:26971"
# ========================================================================


def find_col(columns, keywords):
    """Return first column whose name contains any keyword (case-insensitive)."""
    for kw in keywords:
        for c in columns:
            if kw in c.lower():
                return c
    return None


def load_crashes():
    print(f"Loading crash data from {CRASH_CSV} ...")
    df = pd.read_csv(CRASH_CSV, low_memory=False)
    cols = list(df.columns)

    lat_col = CRASH_LAT_COL or find_col(cols, ["latitude", "lat"])
    lon_col = CRASH_LON_COL or find_col(cols, ["longitude", "lon"])
    street_col = CRASH_STREET_COL or find_col(cols, ["street_name", "streetname", "street"])
    loc_wkt_col = CRASH_LOCATION_WKT_COL or find_col(cols, ["location"])

    print(f"  detected lat column:    {lat_col}")
    print(f"  detected lon column:    {lon_col}")
    print(f"  detected street column: {street_col}")

    if lat_col and lon_col:
        df = df.dropna(subset=[lat_col, lon_col]).copy()
        df["__geometry"] = [Point(xy) for xy in zip(df[lon_col], df[lat_col])]
    elif loc_wkt_col:
        print(f"  no lat/lon columns found, parsing WKT from: {loc_wkt_col}")
        df = df.dropna(subset=[loc_wkt_col]).copy()
        df["__geometry"] = df[loc_wkt_col].apply(wkt.loads)
    else:
        sys.exit(
            "ERROR: could not find latitude/longitude or a WKT location column in the crash CSV."
        )

    if street_col is None:
        print("  WARNING: no street name column found in crash data -- will rely entirely on spatial matching to roads.")

    gdf = gpd.GeoDataFrame(df, geometry="__geometry", crs="EPSG:4326")
    gdf = gdf.rename_geometry("geometry")
    if street_col:
        gdf = gdf.rename(columns={street_col: "crash_street_name"})
    print(f"  loaded {len(gdf):,} crashes with valid coordinates")
    return gdf, street_col is not None


def load_roads():
    print(f"Loading road data from {ROAD_CSV} ...")
    df = pd.read_csv(ROAD_CSV, low_memory=False)
    cols = list(df.columns)

    geom_col = ROAD_GEOM_COL or find_col(cols, ["the_geom", "geom", "wkt", "geometry"])
    street_col = ROAD_STREET_COL or find_col(cols, ["street_nam", "streetname", "street_name", "st_name", "name"])

    print(f"  detected geometry column: {geom_col}")
    print(f"  detected street column:   {street_col}")

    if geom_col is None or street_col is None:
        sys.exit("ERROR: could not auto-detect the geometry and/or street name column in the road CSV.")

    df = df.dropna(subset=[geom_col, street_col]).copy()
    df["__geometry"] = df[geom_col].apply(wkt.loads)
    gdf = gpd.GeoDataFrame(df, geometry="__geometry", crs="EPSG:4326")
    gdf = gdf.rename_geometry("geometry")
    gdf = gdf.rename(columns={street_col: "street_name"})
    print(f"  loaded {len(gdf):,} road segments covering {gdf['street_name'].nunique():,} unique street names")
    return gdf


def match_crashes_to_streets(crashes_gdf, roads_gdf, has_street_col):
    print("Matching crashes to nearest street segment ...")
    roads_proj = roads_gdf.to_crs(PROJECTED_CRS)
    crashes_proj = crashes_gdf.to_crs(PROJECTED_CRS)

    joined = gpd.sjoin_nearest(
        crashes_proj,
        roads_proj[["street_name", "geometry"]],
        max_distance=MAX_MATCH_DISTANCE_METERS,
        distance_col="__match_dist",
        how="left",
    )

    matched_col = "street_name"
    n_unmatched = joined[matched_col].isna().sum()
    if n_unmatched:
        print(f"  {n_unmatched:,} crashes could not be matched to any street within {MAX_MATCH_DISTANCE_METERS}m and will be excluded from street totals (they will still be shown as dots).")

    counts = (
        joined.dropna(subset=[matched_col])
        .groupby(matched_col)
        .size()
        .rename("crash_count")
        .reset_index()
    )
    print(f"  computed totals for {len(counts):,} streets")
    return counts


def build_map(roads_gdf, street_counts, crashes_gdf):
    print("Building map ...")
    roads_with_counts = roads_gdf.merge(street_counts, on="street_name", how="left")
    roads_with_counts["crash_count"] = roads_with_counts["crash_count"].fillna(0).astype(int)

    dissolved = roads_with_counts.dissolve(by="street_name", aggfunc={"crash_count": "max"}).reset_index()

    center = [crashes_gdf.geometry.y.mean(), crashes_gdf.geometry.x.mean()]
    m = folium.Map(location=center, zoom_start=12, tiles="cartodbpositron", prefer_canvas=True)

    max_count = max(dissolved["crash_count"].max(), 1)
    colormap = cm.LinearColormap(
        colors=["#2b83ba", "#ffffbf", "#d7191c"],
        vmin=0,
        vmax=max_count,
        caption="Total crashes on street",
    )

    def style_fn(feature):
        count = feature["properties"]["crash_count"]
        return {"color": colormap(count), "weight": 4, "opacity": 0.85}

    def highlight_fn(feature):
        return {"weight": 8, "opacity": 1}

    street_layer = folium.GeoJson(
        dissolved.__geo_interface__,
        name="Streets (colored by total crashes)",
        style_function=style_fn,
        highlight_function=highlight_fn,
        tooltip=folium.GeoJsonTooltip(
            fields=["street_name", "crash_count"],
            aliases=["Street:", "Total crashes:"],
            sticky=True,
        ),
    )
    street_layer.add_to(m)
    colormap.add_to(m)

    dots_gdf = crashes_gdf
    if 0 < DOT_SAMPLE_FRACTION < 1:
        dots_gdf = dots_gdf.sample(frac=DOT_SAMPLE_FRACTION, random_state=0)
        print(f"  plotting a {DOT_SAMPLE_FRACTION:.0%} sample: {len(dots_gdf):,} dots")
    elif len(dots_gdf) > MAX_DOT_POINTS:
        dots_gdf = dots_gdf.sample(n=MAX_DOT_POINTS, random_state=0)
        print(f"  plotting a capped sample of {len(dots_gdf):,} crash dots")
    else:
        print(f"  plotting all {len(dots_gdf):,} crash dots")

    locations = [[pt.y, pt.x] for pt in dots_gdf.geometry]
    FastMarkerCluster(locations, name="Individual crash locations").add_to(m)

    folium.LayerControl(collapsed=False).add_to(m)
    m.save(OUTPUT_HTML)
    print(f"Saved map to {OUTPUT_HTML}")


def main():
    crashes_gdf, has_street_col = load_crashes()
    roads_gdf = load_roads()
    street_counts = match_crashes_to_streets(crashes_gdf, roads_gdf, has_street_col)
    build_map(roads_gdf, street_counts, crashes_gdf)


if __name__ == "__main__":
    main()