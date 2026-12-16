# Maritime Border Delimiter

A command-line tool, written for the **Design of Algorithms** course (Minor in Computer Science, Instituto Superior Técnico), that proposes maritime border delimitations from seabed survey points, following the UN Convention on the Law of the Sea (UNCLOS).

---

## What it does

Given a file of seabed points (ID, latitude, longitude), the tool draws a polygon border around them and reports its area. It can do this in three ways:

- **Convex hull:** the outer boundary of all points, with no distance limit
- **Optimal delimitation:** the largest-area polygon in which no two consecutive points are further apart than a maximum distance, found with a modified depth-first search over a graph of the points
- **Approximate delimitation:** a faster heuristic for larger datasets

It measures distances in nautical miles (geodesic), computes areas with the shoelace formula, checks that borders don't cross themselves, and saves the result as an interactive HTML map with `folium`.

## Running it

```bash
pip install geopy folium matplotlib pythonds3
python maritime_border_delimiter.py
```

Then type commands:

| Command | What it does |
| :--- | :--- |
| `import_points <file>` | Loads a tab-separated file of points (`id`, `latitude`, `longitude`) |
| `draw_hull` | Convex hull, with its area and run time |
| `draw_optimal_delimitation` | Largest-area border under the distance limit |
| `draw_approx_delimitation` | Faster approximate border |
| `make_map` | Saves an HTML map of the points and current border |
| `quit` | Exits |
