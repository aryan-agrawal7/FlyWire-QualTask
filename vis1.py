import pandas as pd, networkx as nx, gzip, urllib.request
from pyvis.network import Network

# ── Load your solution
sol = pd.read_csv("output/best_shared_circuit.csv")
fafb_nodes = set(sol["FAFB.csv"].astype(str))

# ── Download FAFB metadata from Codex
def fetch_codex(product):
    url = f"https://codex.flywire.ai/api/download_resource?data_product={product}&dataset=fafb"
    with urllib.request.urlopen(url) as r:
        return pd.read_csv(gzip.open(r), dtype=str)

cell_types = fetch_codex("consolidated_cell_types")
neurons = fetch_codex("neurons")

# Merge metadata
meta = pd.merge(cell_types, neurons, on="root_id", how="outer").set_index("root_id")
meta = meta[meta.index.isin(fafb_nodes)]

# ── Load FAFB edges and keep only internal edges
edges_df = pd.read_csv("data/FAFB.csv", dtype=str)
src_col, dst_col = "source neuron id", "target neuron id"
internal = edges_df[
    edges_df[src_col].isin(fafb_nodes) & edges_df[dst_col].isin(fafb_nodes)
]

# ── Build graph
G = nx.DiGraph()
G.add_nodes_from(fafb_nodes)
G.add_edges_from(zip(internal[src_col], internal[dst_col]))

# ── Keep top-200 nodes by degree for a readable plot
top_nodes = sorted(G.nodes(), key=lambda n: G.degree(n), reverse=True)[:200]
G_sub = G.subgraph(top_nodes).copy()

# ── Color map by superclass
CLASS_COLORS = {
    "sensory":       "#1D9E75",   # teal
    "ascending":     "#7F77DD",   # purple
    "descending":    "#D85A30",   # coral
    "central":       "#378ADD",   # blue
    "motor":         "#BA7517",   # amber
    "visual":        "#D4537E",   # pink
    "modulatory":    "#888780",   # gray
}

net = Network(height="700px", width="100%", directed=True, bgcolor="#ffffff")
for node in G_sub.nodes():
    sc, ct, nt = "unknown", "", ""
    if node in meta.index:
        row = meta.loc[node]
        if isinstance(row, pd.DataFrame):
            row = row.iloc[0]
        if "super_class" in meta.columns and not pd.isna(row["super_class"]):
            sc = row["super_class"]
        if "cell_type" in meta.columns and not pd.isna(row["cell_type"]):
            ct = row["cell_type"]
        elif "primary_type" in meta.columns and not pd.isna(row["primary_type"]):
            ct = row["primary_type"]
        if "nt_type" in meta.columns and not pd.isna(row["nt_type"]):
            nt = row["nt_type"]
            
    color = CLASS_COLORS.get(sc, "#B4B2A9")
    size  = max(8, min(30, G_sub.degree(node) * 1.5))
    net.add_node(node, label=ct or node[:8], color=color,
                 size=size, title=f"{ct}\n{sc}\nNT: {nt}")
for u, v in G_sub.edges():
    net.add_edge(u, v)

net.set_options('{"physics":{"barnesHut":{"gravitationalConstant":-8000}}}')
net.write_html("circuit_network.html", notebook=False)
print("Saved circuit_network.html")