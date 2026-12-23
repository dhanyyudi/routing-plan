# Routing Plan — QGIS Plugin

Routes with turn-by-turn directions, isochrones, OD matrix and map matching for **QGIS 3.44 LTR and QGIS 4**.

<img src="routing_plan/icons/icon.svg" width="64" height="64" alt="Routing Plan icon">

## Route sources

| Source | Area | What you need |
|---|---|---|
| [NusaRoad](https://route.dhanypedia.com) (default) | Indonesia | Nothing for the demo mode, which has small limits. For more, an API key. A Free account costs nothing. |
| [Valhalla](https://github.com/valhalla/valhalla) server | The whole world, or the area of your own server | Nothing. The default is the [public server of FOSSGIS](https://valhalla.openstreetmap.de), for light use only. You can enter the address of your own server in Settings. |
| [OSRM](https://project-osrm.org/) | The whole world | Nothing. The default is the public demo server, for light use only. |

Each source has different features:

| Feature | NusaRoad | Valhalla | OSRM |
|---|---|---|---|
| Route with directions | Yes | Yes | Yes |
| Fastest order of stops | Custom API plan | Yes | Yes |
| Isochrones | Yes | Yes | No |
| OD Matrix | Yes | Yes | Yes |
| Map Matching | Custom API plan | Yes | Yes |
| Snap to Road | No | Yes | Yes |
| Elevation Profile | No | Yes | No |
| Expansion (debug) | No | Yes | No |

Without an API key, NusaRoad runs in demo mode. It permits routes with 10 points, a matrix of 5 × 5, and isochrones of 30 minutes or 15 km. Each network can send 6 requests per minute and 20 per hour. All users together also have a daily limit.

The NusaRoad Free plan permits 100 origin and destination pairs in one matrix. It permits isochrones of 30 minutes or 15 km, with 2 contours.

## Features

- Load points from CSV, Excel (XLSX), GeoJSON, KML or a QGIS layer, or click them on the map
- Vehicles: car, motorcycle, scooter, taxi, van, light truck 4 t, truck, bus, bicycle and walking (the list depends on the route source)
- Avoid motorways, toll roads, ferries, tracks or living streets
- Leave now, depart at a time, or arrive by a time
- Directions panel, and one color for each leg on the map
- Export to HTML, GeoJSON, KML and GeoPackage
- Archive routes as named layer groups
- English and Indonesian interface and directions
- Light and dark QGIS themes

## Installation

### From the QGIS plugin repository

1. In QGIS, open **Plugins → Manage and Install Plugins → Settings**.
2. Turn on **Show also experimental plugins**.
3. Find **Routing Plan** and install it.

### From a ZIP file

1. Download `routing_plan.zip` from [Releases](https://github.com/dhanyyudi/routing-plan/releases).
2. In QGIS, open **Plugins → Manage and Install Plugins → Install from ZIP**.
3. Select the ZIP file.

### For development

```bash
git clone git@github.com:dhanyyudi/routing-plan.git
ln -s "$(pwd)/routing-plan/routing_plan" \
  ~/Library/Application\ Support/QGIS/QGIS3/profiles/default/python/plugins/routing_plan
```

For QGIS 4, replace `QGIS3` with `QGIS4`. The code must work with both PyQt5 and PyQt6: import Qt from `qgis.PyQt`, and write enums with their full name, for example `Qt.AlignmentFlag.AlignLeft`.

## Use your own NusaRoad key

1. Make an account at [route.dhanypedia.com](https://route.dhanypedia.com).
2. Create an API key. Leave **Allowed domains** empty, because QGIS is not a website.
3. In the QGIS menu bar, open **Routing Plan → Settings** and paste the key.

QGIS stores the key encrypted in its authentication database. QGIS can ask for your master password.

## Compute a route

1. Click the **Routing Plan** icon.
2. Choose the route source.
3. In **Points**, add at least 2 points.
4. In **Vehicle**, choose a vehicle.
5. In **Options**, set what to avoid, the time, and the language of the directions.
6. Click **Compute route**.

The other tools are in the **Routing Plan** menu of the QGIS menu bar.

## Privacy

The plugin sends the coordinates of your points to the route source that you choose. A route that you export to HTML loads its map from OpenStreetMap when you open the file.

## Map data

Road data © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors, [ODbL](https://opendatacommons.org/licenses/odbl/). You can [report a map error](https://www.openstreetmap.org/fixthemap).

The public servers have usage rules, for example a maximum of 1 request each second. Read the [terms of FOSSGIS](https://www.fossgis.de/arbeitsgruppen/osm-server/nutzungsbedingungen/). For heavy use, run your own server or use NusaRoad.

## Tests

```bash
uv run --no-project --with pytest --with openpyxl python -m pytest routing_plan/tests
```

Some smoke tests need sample files that are not in this repository. Those tests fail with `FileNotFoundError`.

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE).

## Support

☕ [Buy me a coffee](https://tiptap.gg/dhanypedia/tip) — support the development of this plugin.

## Author

**Dhany Yudi Prasetyo** — [dhanyyudi.prasetyo@gmail.com](mailto:dhanyyudi.prasetyo@gmail.com)

[GitHub Repository](https://github.com/dhanyyudi/routing-plan)
