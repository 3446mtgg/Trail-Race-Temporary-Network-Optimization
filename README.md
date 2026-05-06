# Trail Race Temporary Network Optimization
### Minimum Spanning Tree — MIS Network Optimization Project

> **Course:** Network Optimization Problems in Quantitive Analysis For Decision Making

> **Assignment Type:** GitHub-Based Python Project  
> **Algorithm:** Minimum Spanning Tree (Kruskal's Algorithm)

---

## 1. Real-World Problem Context

Large-scale mountain trail running races—such as ultra-marathons and trail series—require organizers to monitor athletes in real time throughout remote, mountainous terrain where cellular coverage is unavailable or unreliable.

During such events, a temporary local area network must be deployed across the course to transmit:
- **Athlete biometrics** (heart rate, GPS position) from IoT wearables
- **Chip timing data** at each checkpoint
- **Emergency distress signals** from athlete transponders

The network is constructed within 24–48 hours before the race and dismantled immediately afterward. Because the infrastructure is entirely temporary, **minimizing the total length of cable and number of repeater links deployed is a direct proxy for minimizing cost and logistics complexity.**

---

## 2. Problem Definition

**Decision Problem:**  
*Which subset of possible cable/repeater links should be installed to connect all six key race locations at minimum total deployment distance, while guaranteeing full network connectivity?*

This is formulated as a **Minimum Spanning Tree (MST)** problem:

- **Objective:** Minimize Σ distance(u, v) for all selected edges
- **Constraint:** The selected edges must form a spanning tree — i.e., every node is reachable from every other node with no cycles
- **Input:** A weighted undirected graph of race locations and candidate links
- **Output:** The minimum-weight connected subgraph (the MST)

---

## 3. Network Model

The race course is modelled as an undirected weighted graph **G = (V, E, w)** where:

| Symbol | Meaning |
|--------|---------|
| **V** | Set of nodes — key locations on the race course |
| **E** | Set of edges — candidate cable/repeater links between locations |
| **w(e)** | Edge weight — physical distance in metres (lower = cheaper) |

---

## 4. Nodes and Edges

### Nodes (6 locations)

| Node | Role | Description |
|------|------|-------------|
| `Start_Line` | Race start | Base of operations; houses main router and timing equipment |
| `Forest_CP1` | Checkpoint 1 | Mid-forest relay; athlete chip timing station |
| `Summit_CP2` | Checkpoint 2 | Mountain summit; highest point, requires repeater links |
| `Medical_Tent` | Medical station | Emergency response hub; must stay connected at all times |
| `Finish_Line` | Race finish | Final timing and results broadcast point |
| `Media_Center` | Media hub | Live results feed, commentary, and sponsor streaming |

### Edges (12 candidate links)

| Source | Target | Distance (m) | Link Type | Terrain |
|--------|--------|-------------|-----------|---------|
| Start_Line | Forest_CP1 | 1,200 | fiber_optic | moderate |
| Start_Line | Medical_Tent | 800 | fiber_optic | easy |
| Start_Line | Finish_Line | 3,500 | fiber_optic | easy |
| Forest_CP1 | Summit_CP2 | 950 | repeater_link | hard |
| Forest_CP1 | Medical_Tent | 1,100 | fiber_optic | moderate |
| Forest_CP1 | Finish_Line | 2,800 | fiber_optic | moderate |
| Summit_CP2 | Medical_Tent | 1,400 | repeater_link | hard |
| Summit_CP2 | Media_Center | 1,750 | repeater_link | hard |
| Summit_CP2 | Finish_Line | 2,100 | repeater_link | hard |
| Medical_Tent | Finish_Line | 1,600 | fiber_optic | easy |
| Medical_Tent | Media_Center | 900 | fiber_optic | easy |
| Finish_Line | Media_Center | 400 | fiber_optic | easy |

> **Data source:** Hypothetical dataset constructed to reflect realistic mountain race venue layouts. Distances are representative of typical Alpine/trail race course dimensions.

---

## 5. Selected Algorithm — Minimum Spanning Tree

**Algorithm:** Kruskal's Algorithm  
**Library:** `networkx.minimum_spanning_tree(G, algorithm='kruskal', weight='weight')`

### Why MST?

| Criterion | Justification |
|-----------|--------------|
| **Full connectivity required** | Every node must be reachable; no isolated checkpoints |
| **Cost minimization** | Temporary deployment — fewer metres = less cable, fewer poles, less labour |
| **No directional flow** | Data flows bidirectionally; an undirected model is appropriate |
| **No single source/sink** | MST is preferred over Shortest Path or Max Flow for infrastructure-level problems |

### How Kruskal's Algorithm Works

1. Sort all edges by weight (distance) in ascending order
2. Initialize an empty spanning tree
3. Iterate through edges: add each edge if it does **not** create a cycle (using Union-Find)
4. Stop when `|V| - 1` edges have been added (tree is complete)

---

## 6. Python Implementation

**Main script:** `src/solution.py`

The code is organized into five modular functions:

```python
load_network_data(filepath)    # Load CSV → DataFrame
build_graph(df)                # DataFrame → NetworkX weighted graph
solve_mst(G)                   # Compute MST via Kruskal's algorithm
visualize_network(G, mst, path) # Side-by-side network visualization
save_results(G, mst, path)     # Write summary to .txt
```

The graph was created using **NetworkX**. Nodes represent physical race locations (checkpoints, medical station, media center). Edges represent possible temporary cable or wireless repeater links between those locations. The weight on each edge is the physical distance in metres, representing the deployment cost of that link. Kruskal's MST algorithm finds the minimum-weight set of links that keeps all six locations fully connected — ensuring IoT sensor data, chip timing signals, and emergency communications flow without interruption throughout the race.

---

## 7. Results

### MST Solution

| Metric | Value |
|--------|-------|
| Nodes connected | 6 / 6 |
| Links selected (MST edges) | 5 |
| **Total MST distance** | **4,150 m (4.15 km)** |
| Full candidate network distance | 18,500 m (18.50 km) |
| **Distance / cost saved** | **14,350 m — 77.6% reduction** |

### Selected MST Links

| Link | Distance | Type |
|------|----------|------|
| Finish_Line ↔ Media_Center | 400 m | fiber_optic |
| Start_Line ↔ Medical_Tent | 800 m | fiber_optic |
| Medical_Tent ↔ Media_Center | 900 m | fiber_optic |
| Forest_CP1 ↔ Summit_CP2 | 950 m | repeater_link |
| Forest_CP1 ↔ Medical_Tent | 1,100 m | fiber_optic |

### Network Visualization

![Network Visualization](results/network_visualization.png)

*Left: All 12 candidate links. Right: The 5 MST-selected links (red) that form the optimal network.*

---

## 8. Managerial Interpretation

The MST solution provides a clear, actionable infrastructure plan for race organizers:

**Cost Reduction:** By deploying only 5 of the 12 candidate links, the organization reduces total cable/repeater infrastructure by 77.6% (14,350 m saved). At typical temporary fiber costs of ~€8–12/metre, this translates to approximately **€115,000–172,000 in direct savings** per race event.

**Operational Reliability:** The MST guarantees that all six locations remain fully connected. The Medical Tent—the highest-priority node for athlete safety—is connected via two short, easy-terrain fiber links, minimizing the risk of signal loss during emergencies.

**Scalability:** If a future race adds a new checkpoint, a single new edge and a re-run of the algorithm updates the optimal plan in milliseconds, making the Python solution reusable across race editions.

**Strategic Insight:** The algorithm naturally favors flat, easy-terrain links near the finish area, routing the mountain summit through a short ridge-top repeater link to Forest CP1. This reflects real-world best practice: avoid expensive hard-terrain cabling wherever a shorter alternative exists.

---

## 9. How to Run the Code

### Prerequisites

```bash
pip install -r requirements.txt
```

### Run the main solution

```bash
python src/solution.py
```

Outputs will be written to `results/`:
- `network_visualization.png` — visual comparison of full graph vs MST
- `solution_output.txt` — plain-text summary of the solution

### Run the Jupyter Notebook (interactive analysis)

```bash
jupyter notebook notebooks/analysis.ipynb
```

---

## 10. References

See [`references/references.md`](references/references.md) for full citations.

Key sources:
- Kruskal, J. B. (1956). On the shortest spanning subtree of a graph. *PAMS.*
- NetworkX Developers (2024). *NetworkX Documentation.* https://networkx.org/
- Laudon & Laudon (2022). *Management Information Systems* (17th ed.). Pearson.
- Atzori et al. (2010). The Internet of Things: A survey. *Computer Networks.*

---

## Repository Structure

```
mis-network-optimization-project/
├── README.md
├── requirements.txt
├── data/
│   └── network_data.csv
├── src/
│   └── solution.py
├── notebooks/
│   └── analysis.ipynb
├── results/
│   ├── network_visualization.png
│   └── solution_output.txt
└── references/
    └── references.md
```
