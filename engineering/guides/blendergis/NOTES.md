# BlenderGIS: a real site in Blender — notes

**Source:** [domlysz/BlenderGIS](https://github.com/domlysz/BlenderGIS) @ `2add45f` (20 December 2025), version 2.2.14. GPL-3.0-or-later. Read 27 December 2026. **Nothing copied:** install it as a Blender add-on.

## What it does

Puts a building where it really stands. It brings maps, terrain, roads and neighbouring buildings into Blender at real scale and position.

| Brings in | From |
|---|---|
| Buildings, roads, water, land use | OpenStreetMap, by area, as 3D blocks where heights are recorded |
| Terrain | NASA's SRTM heights through OpenTopography (free key needed), or your own GeoTIFF or ASC |
| A client's survey and plots | Shapefile and GeoTIFF |
| A map or satellite picture under the model | Google, Bing, Esri, OpenStreetMap and others |
| Camera positions | Geotagged site photos |

## When to use it

- **The opening of a real-estate or construction film:** city, district, plot, building.
- **Checking a site model** against the real street layout and slope.
- **News maps in 3D,** where position and scale must be right.
- **Not as a survey.** SRTM's heights are roughly 30 m apart, so a building plot is a handful of points. Use the client's drawings for levels.

## Rights: read before anything leaves the building

| Source | In a film |
|---|---|
| **OpenStreetMap data** (buildings, roads) | Allowed, with the credit "© OpenStreetMap contributors". It is under the ODbL, which also has rules for passing the data on, such as inside a `.blend`. Tell the client first |
| **Google, Bing and Esri map pictures** | Their own terms apply, and showing them in Blender is not permission to publish them. Use them to line things up, then hide them |
| **SRTM terrain** | Free to use; credit NASA and OpenTopography |
| **The client's survey** | Theirs. Agree what may be shown |

The same caution is in [`prompts/film-styles/white-model`](../../../prompts/film-styles/white-model/STYLE.md), which prefers a city's own open data where it exists.

## Using it

1. Download the repo as a ZIP, then Preferences → Add-ons → Install from Disk → enable **BlenderGIS**.
2. Get a free key from opentopography.org and paste it into the add-on's preferences.
3. GIS menu → Web geodata → **Basemap**, find the place, zoom to the site and press `E` to fix it in the scene.
4. **Get SRTM** for terrain, then **Get OSM** for buildings and roads.
5. Fix the heights. Many buildings have none recorded, and the add-on fills in 20 m. **Don't let a made-up height pass as real:** set the neighbours the film shows from drawings or photos, and leave the rest plain.
6. Move the site to the scene's centre before modelling. Real coordinates are huge numbers, and Blender and Unreal both jitter far from zero.

## Is it still alive?

No change for a year. It allows Blender 5 and refuses anything newer. A search of its code found none of the functions Blender 5 removed, but it has not been run here. If it fails, [Blosm](https://github.com/vvoovv/blosm) does buildings and terrain too; it has not been reviewed.

**Not tested here:** the test that would have loaded it in Blender was not allowed in this session.
