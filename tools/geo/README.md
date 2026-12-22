# Map data

The voyage map and the title globe draw land from data baked into `src/template.html`:

| constant | what | built by |
|---|---|---|
| `WORLD` | base coastline (110m-level) | original build, kept as is |
| `ISLES` | small islands and atolls near any voyage, merged to what each view can show | `build_islands.py` |
| `ISLB` | larger islands (Sardinia, Crete, ...) with real coastlines; drawn as land | `build_islands.py` |
| `DESP` / `ICEP` | flat desert and ice regions | `build_land_classes.py` |
| `LANDM` | 1° land mask (base64) used to keep map decorations in open water | inline in the template |

Rebuild:

```
bash tools/geo/fetch_data.sh          # Natural Earth, public domain
python3 tools/geo/extract.py          # routes + base coastline out of the template
python3 tools/geo/build_islands.py
python3 tools/geo/build_land_classes.py
# then paste data/*.path into the constants of the same name in src/template.html
```
