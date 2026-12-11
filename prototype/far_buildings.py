"""Trial: buildings for the zoomed-out view (z8-z9), where the main tile file
has none because it starts at z10 (README.md "Buildings at z8 and z9").

    python prototype/far_buildings.py WORK_DIR MIN_AREA_Z8 MIN_AREA_Z9

Reads WORK_DIR/rooflines.ndjson (written by prototype/rooflines.py) and writes
two inputs for a z8-z9 tippecanoe build, each holding only footprints of at
least MIN_AREA_Z9 m2 (MIN_AREA_Z8 from z8):
  far-footprints.ndjson  the outlines as published
  far-boxes.ndjson       each outline's smallest enclosing rotated rectangle
"""
import json
import sys

import shapely

work, z8_area, z9_area = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
counts = {8: 0, 9: 0}
with open(f"{work}/rooflines.ndjson") as f, \
        open(f"{work}/far-footprints.ndjson", "w") as foot, open(f"{work}/far-boxes.ndjson", "w") as box:
    for line in f:
        ft = json.loads(line)
        area = float(ft["properties"]["area"])
        if area < z9_area:
            continue
        minzoom = 8 if area >= z8_area else 9
        counts[minzoom] += 1
        h = round(float(ft["properties"]["building_height"]), 1)
        g = ft["geometry"]
        env = shapely.oriented_envelope(shapely.geometry.shape(g))
        for out, geom in ((foot, g), (box, shapely.geometry.mapping(env))):
            out.write(json.dumps({"type": "Feature", "tippecanoe": {"minzoom": minzoom},
                                  "properties": {"h": h}, "geometry": geom}, separators=(",", ":")) + "\n")
print(json.dumps({"from_z8": counts[8], "from_z9_only": counts[9], "total": counts[8] + counts[9]}))
