# Maritime Border Delimiter (UNCLS)

A Python command-line application built for the **Design of Algorithms** course to calculate and plot maritime border delimitation proposals based on United Nations Convention on the Law of the Sea (UNCLS) guidelines.

The tool processes seabed geological coordinates, constructs polygon delimitations subject to maximum distance constraints, and generates interactive map visualizations.

---

## Features & Abstract Data Types (ADTs)

* **Geographic Data Handling (`Point`, `ValidPoints`):** Parses tab-separated point data (`id`, `latitude`, `longitude`)[cite: 1] and computes geodesic distances (in nautical miles) and planar projections.
* **Boundary Management (`Delimitation`):** Models complete or incomplete polygon borders, evaluating areas via the Shoelace formula, verifying self-intersection, and checking segment crossings.
* **Algorithms:**
* **Convex Hull (`ConvexHull`):** Calculates the outer bounding polygon when no distance restriction is applied.
* **Optimal Delimitation (`OptimalDelimitation`):** Employs an altered Depth-First Search (DFS) over a graph representation to maximize polygon area under a maximum distance constraint.
* **Approximate Delimitation (`ApproxDelimitation`):** A time-efficient heuristic for generating valid delimitations on larger datasets[cite: 1, 2].
* **Map Visualization (`FileHandler`):** Renders point sets and boundaries onto interactive HTML maps using `folium`[cite: 1, 2], alongside `matplotlib` plotting capabilities[cite: 1, 2].

---

## Dependencies

* `Python 3.x`
* `geopy`
* `folium`
* `matplotlib`
* `pythonds3`

Install required dependencies via pip:
```bash
pip install geopy folium matplotlib pythonds3
