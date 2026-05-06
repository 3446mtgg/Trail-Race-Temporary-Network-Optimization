"""
Trail Race Temporary Network Optimization
==========================================
Management Information Systems - GitHub-Based Python Project Assignment

Problem: Minimize total cable/link length for a temporary sensor network
         at a mountain trail running race using Minimum Spanning Tree (MST).

Author: MIS Student
Algorithm: Kruskal's MST via NetworkX
"""

import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

# ─────────────────────────────────────────────
# 1. LOAD DATA
# ─────────────────────────────────────────────

def load_network_data(filepath: str) -> pd.DataFrame:
    """
    Load edge data from a CSV file.

    The CSV must contain columns:
        source, target, distance_m, cable_type, terrain_difficulty

    Parameters
    ----------
    filepath : str
        Path to the CSV file.

    Returns
    -------
    pd.DataFrame
        Edge data.
    """
    df = pd.read_csv(filepath)
    print(f"[INFO] Loaded {len(df)} edges from '{filepath}'")
    print(df.to_string(index=False))
    return df


# ─────────────────────────────────────────────
# 2. BUILD GRAPH
# ─────────────────────────────────────────────

def build_graph(df: pd.DataFrame) -> nx.Graph:
    """
    Build an undirected weighted graph from edge data.

    Nodes represent key locations at the race venue.
    Edges represent possible cable or repeater links between them.
    Edge weight = distance in metres (lower → cheaper to deploy).

    Parameters
    ----------
    df : pd.DataFrame
        Edge data with columns: source, target, distance_m, cable_type,
        terrain_difficulty.

    Returns
    -------
    nx.Graph
        Weighted undirected graph.
    """
    G = nx.Graph()

    for _, row in df.iterrows():
        G.add_edge(
            row["source"],
            row["target"],
            weight=row["distance_m"],
            cable_type=row["cable_type"],
            terrain=row["terrain_difficulty"],
        )

    print(f"\n[INFO] Graph created → {G.number_of_nodes()} nodes, "
          f"{G.number_of_edges()} edges")
    return G


# ─────────────────────────────────────────────
# 3. SOLVE: MINIMUM SPANNING TREE
# ─────────────────────────────────────────────

def solve_mst(G: nx.Graph) -> nx.Graph:
    """
    Compute the Minimum Spanning Tree using Kruskal's algorithm.

    The MST identifies the subset of links that connects ALL race
    checkpoints with the MINIMUM total cable/repeater deployment distance,
    reducing infrastructure cost while guaranteeing full connectivity.

    Parameters
    ----------
    G : nx.Graph
        Full network graph.

    Returns
    -------
    nx.Graph
        MST subgraph.
    """
    mst = nx.minimum_spanning_tree(G, algorithm="kruskal", weight="weight")

    total_distance = sum(d["weight"] for _, _, d in mst.edges(data=True))
    full_distance  = sum(d["weight"] for _, _, d in G.edges(data=True))

    print("\n" + "=" * 55)
    print("  MINIMUM SPANNING TREE — RESULTS")
    print("=" * 55)
    print(f"  Nodes covered     : {mst.number_of_nodes()}")
    print(f"  MST edges used    : {mst.number_of_edges()}")
    print(f"  Total MST distance: {total_distance:,} m  ({total_distance/1000:.2f} km)")
    print(f"  Full graph dist.  : {full_distance:,} m  ({full_distance/1000:.2f} km)")
    print(f"  Distance saved    : {full_distance - total_distance:,} m "
          f"({(1 - total_distance/full_distance)*100:.1f}%)")
    print("=" * 55)

    print("\n  MST edges selected:")
    for u, v, d in sorted(mst.edges(data=True), key=lambda x: x[2]["weight"]):
        print(f"    {u:20s} ↔ {v:20s}  {d['weight']:>5} m  [{d['cable_type']}]")

    return mst


# ─────────────────────────────────────────────
# 4. VISUALIZE
# ─────────────────────────────────────────────

# Approximate geographic-style layout for race course
NODE_POSITIONS = {
    "Start_Line":   (0.0, 0.0),
    "Forest_CP1":   (1.5, 1.2),
    "Summit_CP2":   (2.8, 2.5),
    "Medical_Tent": (1.0, -0.8),
    "Finish_Line":  (3.5, 0.0),
    "Media_Center": (3.5, -0.9),
}

NODE_COLORS = {
    "Start_Line":   "#2ecc71",   # green  – start
    "Forest_CP1":   "#3498db",   # blue   – checkpoint
    "Summit_CP2":   "#9b59b6",   # purple – summit checkpoint
    "Medical_Tent": "#e74c3c",   # red    – medical
    "Finish_Line":  "#f39c12",   # orange – finish
    "Media_Center": "#1abc9c",   # teal   – media
}

NODE_LABELS = {
    "Start_Line":   "Start\nLine",
    "Forest_CP1":   "Forest\nCP1",
    "Summit_CP2":   "Summit\nCP2",
    "Medical_Tent": "Medical\nTent",
    "Finish_Line":  "Finish\nLine",
    "Media_Center": "Media\nCenter",
}


def visualize_network(G: nx.Graph, mst: nx.Graph, output_path: str) -> None:
    """
    Produce a side-by-side visualisation:
        • Left  : Full candidate network (all possible links)
        • Right : Optimal MST (selected links only)

    Parameters
    ----------
    G          : full graph
    mst        : minimum spanning tree subgraph
    output_path: where to save the PNG
    """
    fig, axes = plt.subplots(1, 2, figsize=(18, 8))
    fig.patch.set_facecolor("#f8f9fa")

    pos    = NODE_POSITIONS
    colors = [NODE_COLORS.get(n, "#95a5a6") for n in G.nodes()]
    labels = NODE_LABELS

    def _draw(ax, graph, title, highlight_mst_edges=False):
        ax.set_facecolor("#eef2f7")
        ax.set_title(title, fontsize=14, fontweight="bold", pad=12)

        # Non-MST edges (greyed out in MST panel)
        if highlight_mst_edges:
            mst_edge_set = set(mst.edges()) | {(v, u) for u, v in mst.edges()}
            other_edges  = [(u, v) for u, v in graph.edges()
                            if (u, v) not in mst_edge_set]
            nx.draw_networkx_edges(graph, pos, edgelist=other_edges,
                                   edge_color="#cccccc", width=1.2,
                                   style="dashed", ax=ax)
            nx.draw_networkx_edges(graph, pos, edgelist=list(mst.edges()),
                                   edge_color="#e74c3c", width=3.5, ax=ax)
        else:
            nx.draw_networkx_edges(graph, pos,
                                   edge_color="#7f8c8d", width=1.5, ax=ax)

        # Edge weight labels
        edge_labels = {(u, v): f"{d['weight']} m"
                       for u, v, d in graph.edges(data=True)}
        nx.draw_networkx_edge_labels(graph, pos, edge_labels=edge_labels,
                                     font_size=7, font_color="#2c3e50", ax=ax)

        # Nodes
        nx.draw_networkx_nodes(graph, pos,
                               node_color=[NODE_COLORS.get(n, "#95a5a6")
                                           for n in graph.nodes()],
                               node_size=1400, ax=ax)
        nx.draw_networkx_labels(graph, pos, labels=labels,
                                font_size=7, font_weight="bold",
                                font_color="white", ax=ax)
        ax.axis("off")

    _draw(axes[0], G,   "Full Candidate Network\n(all possible links)")
    _draw(axes[1], G,   "Optimal MST Solution\n(minimum-cost connected network)",
          highlight_mst_edges=True)

    # Legend
    mst_total = sum(d["weight"] for _, _, d in mst.edges(data=True))
    legend_elements = [
        mpatches.Patch(color="#e74c3c", label=f"MST edges  (total: {mst_total:,} m)"),
        mpatches.Patch(color="#cccccc", label="Unused candidate links"),
    ]
    axes[1].legend(handles=legend_elements, loc="lower right", fontsize=9)

    plt.suptitle(
        "Trail Race Temporary Network Optimization\n"
        "Minimum Spanning Tree — MIS Network Optimization Project",
        fontsize=16, fontweight="bold", y=1.01
    )
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    print(f"\n[INFO] Visualization saved → '{output_path}'")
    plt.close()


# ─────────────────────────────────────────────
# 5. SAVE RESULTS
# ─────────────────────────────────────────────

def save_results(G: nx.Graph, mst: nx.Graph, output_path: str) -> None:
    """
    Write a plain-text summary of the MST solution to a file.

    Parameters
    ----------
    G          : full graph
    mst        : minimum spanning tree
    output_path: destination .txt file
    """
    mst_total  = sum(d["weight"] for _, _, d in mst.edges(data=True))
    full_total = sum(d["weight"] for _, _, d in G.edges(data=True))
    savings    = full_total - mst_total

    lines = [
        "=" * 60,
        "  TRAIL RACE NETWORK OPTIMIZATION — SOLUTION OUTPUT",
        "=" * 60,
        "",
        "PROBLEM TYPE : Minimum Spanning Tree (MST)",
        "ALGORITHM    : Kruskal's Algorithm (via NetworkX)",
        "",
        f"Total nodes (locations) : {mst.number_of_nodes()}",
        f"MST edges selected      : {mst.number_of_edges()}",
        f"Total MST distance      : {mst_total:,} m ({mst_total/1000:.2f} km)",
        f"Full graph distance     : {full_total:,} m ({full_total/1000:.2f} km)",
        f"Distance / cost saved   : {savings:,} m ({savings/1000:.2f} km) "
        f"— {(savings/full_total)*100:.1f}% reduction",
        "",
        "SELECTED LINKS (MST EDGES):",
        "-" * 60,
    ]

    for u, v, d in sorted(mst.edges(data=True), key=lambda x: x[2]["weight"]):
        lines.append(
            f"  {u:20s} ↔ {v:20s}  {d['weight']:>5} m  "
            f"[{d['cable_type']}] terrain: {d['terrain']}"
        )

    lines += [
        "",
        "MANAGERIAL INTERPRETATION:",
        "-" * 60,
        "The MST solution identifies the minimum-cost set of cable/repeater",
        "links that keeps all six race locations fully connected. Deploying",
        f"only {mst.number_of_edges()} links instead of all {G.number_of_edges()} candidates reduces",
        f"total infrastructure by {savings:,} m ({(savings/full_total)*100:.1f}%), cutting equipment,",
        "installation time, and post-event teardown costs—while guaranteeing",
        "uninterrupted IoT sensor data, chip timing, and emergency signals",
        "across the entire mountain course.",
        "",
        "=" * 60,
    ]

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))

    print(f"[INFO] Results saved → '{output_path}'")


# ─────────────────────────────────────────────
# 6. MAIN
# ─────────────────────────────────────────────

def main():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    data_path  = os.path.join(base_dir, "data",    "network_data.csv")
    viz_path   = os.path.join(base_dir, "results", "network_visualization.png")
    out_path   = os.path.join(base_dir, "results", "solution_output.txt")

    os.makedirs(os.path.join(base_dir, "results"), exist_ok=True)

    df  = load_network_data(data_path)
    G   = build_graph(df)
    mst = solve_mst(G)

    visualize_network(G, mst, viz_path)
    save_results(G, mst, out_path)

    print("\n[DONE] All outputs written to results/")


if __name__ == "__main__":
    main()
