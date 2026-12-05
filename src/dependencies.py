"""
Important business service mapping, concentration analysis and scenario
testing (Part 6).

  1. Map each important business service (IBS) to the suppliers it depends on,
     directly and indirectly (through fourth parties).
  2. Measure concentration and "blast radius": how many services fail if a
     given supplier or fourth party fails.
  3. Run severe but plausible scenarios and check them against impact tolerances.

Creates:
  data/ibs_dependencies.csv
  data/blast_radius.csv
  data/scenario_results.csv
  docs/figures/dependency_network.png
  docs/figures/blast_radius.png

Run from the project root (after tiering.py):
    python src/dependencies.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
FIGURES = ROOT / "docs" / "figures"

# Impact tolerances from important_business_services.csv, turned into hours so
# they can be compared with scenario disruption. (Assumption: 1 business day = 24h.)
TOLERANCE_HOURS = {"IBS01": 24, "IBS02": 24, "IBS03": 48, "IBS04": 24, "IBS05": 120, "IBS06": 48}


def load(name):
    return pd.read_csv(DATA / name, keep_default_na=False, na_values=[""]).fillna("")


def split(text):
    return [x for x in text.split(";") if x]


# ---------------------------------------------------------------------------
# 1. Dependency graph
# ---------------------------------------------------------------------------

def build_graph(suppliers, ibs):
    """
    Directed graph where an edge A -> B means "A depends on B":
      IBS -> supplier          (the service uses the supplier)
      supplier -> fourth party (the supplier relies on a sub-contractor)
    A fourth party that is also a direct supplier (e.g. Stratus Cloud) is one node.
    """
    g = nx.DiGraph()
    for _, r in ibs.iterrows():
        g.add_node(r["ibs_id"], kind="service", label=r["name"])
    for _, s in suppliers.iterrows():
        g.add_node(s["name"], kind="supplier", tier=int(s["tier"]))
        for service in split(s["ibs_supported"]):
            g.add_edge(service, s["name"])
        for fp in split(s["fourth_parties"]):
            if fp not in g:
                g.add_node(fp, kind="fourth_party")
            g.add_edge(s["name"], fp)
    return g


def services_hit(g, failed):
    """Every IBS that depends, directly or indirectly, on any failed node."""
    hit = set()
    for node in failed:
        hit |= {n for n in nx.ancestors(g, node) if g.nodes[n]["kind"] == "service"}
    return hit


def ibs_dependency_table(g, ibs):
    rows = []
    for _, r in ibs.iterrows():
        direct = sorted(g.successors(r["ibs_id"]))
        everything = nx.descendants(g, r["ibs_id"])
        indirect = sorted(everything - set(direct))
        rows.append({"ibs_id": r["ibs_id"], "name": r["name"],
                     "direct_suppliers": len(direct), "indirect_dependencies": len(indirect),
                     "direct": "; ".join(direct), "indirect": "; ".join(indirect)})
    return pd.DataFrame(rows)


def blast_radius_table(g, suppliers):
    """For every supplier and fourth party: services lost if it alone fails."""
    hard = set(suppliers.loc[suppliers["substitutability"] == "Hard", "name"])
    rows = []
    for node, attrs in g.nodes(data=True):
        if attrs["kind"] == "service":
            continue
        direct = {p for p in g.predecessors(node) if g.nodes[p]["kind"] == "service"}
        total = services_hit(g, [node])
        rows.append({"name": node, "kind": attrs["kind"], "tier": attrs.get("tier", ""),
                     "services_direct": len(direct), "services_total": len(total),
                     "services_via_others": len(total - direct),
                     "suppliers_relying_on_it": sum(1 for p in g.predecessors(node)
                                                    if g.nodes[p]["kind"] == "supplier"),
                     "hard_to_replace": node in hard,
                     "services": "; ".join(sorted(total))})
    return (pd.DataFrame(rows)
            .sort_values(["services_total", "suppliers_relying_on_it"], ascending=False))


# ---------------------------------------------------------------------------
# 2. Scenarios. All durations and workarounds are documented assumptions.
#   failed:      nodes that fail
#   outage_h:    how long the failure lasts
#   workarounds: IBS -> (hours until the service is restored another way, how)
# Disruption to a service = the workaround time if one exists, otherwise the outage.
# ---------------------------------------------------------------------------

SCENARIOS = {
    "Stratus Cloud regional outage (48h)": {
        "failed": ["Stratus Cloud"], "outage_h": 48,
        "workarounds": {"IBS02": (36, "Restore pricing data from DataVault backups onto Nimbus Cloud"),
                        "IBS04": (12, "Static 'service unavailable' page; clients phone the call centre")},
        "assumption": "A major cloud region is unavailable for 2 days; Stratus-hosted suppliers go down with it.",
    },
    "Ransomware at Meridian Fund Services (5 days)": {
        "failed": ["Meridian Fund Services"], "outage_h": 120,
        "workarounds": {"IBS02": (20, "In-house team prices the main funds manually from Ticker Data")},
        "assumption": "The fund administrator's systems are encrypted; it needs 5 days to rebuild.",
    },
    "Faulty Sentinel update disables all devices (36h)": {
        "failed": ["Sentinel Cyber"], "outage_h": 36,
        "workarounds": {"IBS05": (36, "Statements delayed, but within the 5-day tolerance")},
        "assumption": "A bad security update crashes every Northbridge device; each needs a manual fix "
                      "(as in the July 2024 CrowdStrike outage). Suppliers' own systems keep running.",
    },
    "Ticker Data feed failure (24h)": {
        "failed": ["Ticker Data"], "outage_h": 24,
        "workarounds": {"IBS01": (4, "Traders use prices from broker terminals")},
        "assumption": "The market data feed is down for a full trading day.",
    },
    "Ledgerpoint insolvency (stressed exit)": {
        "failed": ["Ledgerpoint Transfer Agency"], "outage_h": 720,
        "workarounds": {"IBS03": (240, "Emergency transfer of the investor register to an interim provider"),
                        "IBS05": (240, "Statements produced by the interim provider")},
        "assumption": "The transfer agent collapses with no warning; the service is lost until "
                      "the exit plan moves it to another provider.",
    },
}


def run_scenarios(g, ibs, scenarios=SCENARIOS):
    names = dict(zip(ibs["ibs_id"], ibs["name"]))
    rows = []
    for scen, cfg in scenarios.items():
        for service in sorted(services_hit(g, cfg["failed"])):
            hours, how = cfg["workarounds"].get(service, (cfg["outage_h"], "No workaround"))
            disruption = min(hours, cfg["outage_h"])
            rows.append({"scenario": scen, "ibs_id": service, "service": names[service],
                         "disruption_h": disruption, "tolerance_h": TOLERANCE_HOURS[service],
                         "breach": disruption > TOLERANCE_HOURS[service],
                         "how_restored": how, "assumption": cfg["assumption"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# 3. Charts
# ---------------------------------------------------------------------------

def plot_network(g):
    g = g.copy()
    g.remove_nodes_from(list(nx.isolates(g)))   # suppliers linked to no service add only clutter
    layer = {"service": 0, "supplier": 1, "fourth_party": 2}
    for n, a in g.nodes(data=True):
        g.nodes[n]["layer"] = layer[a["kind"]]
    # A direct supplier that is also a fourth party sits with the fourth parties
    for n in g.nodes:
        if g.nodes[n]["kind"] == "supplier" and any(
                g.nodes[p]["kind"] == "supplier" for p in g.predecessors(n)):
            g.nodes[n]["layer"] = 2
    pos = nx.multipartite_layout(g, subset_key="layer", align="vertical", scale=2)
    colours = {"service": "#2c7fb8", "supplier": "#bdbdbd", "fourth_party": "#e6550d"}
    node_colours = []
    for n, a in g.nodes(data=True):
        c = colours[a["kind"]]
        if a["kind"] == "supplier" and a.get("tier") == 1:
            c = "#fdae6b"
        if a["kind"] == "supplier" and g.in_degree(n) and any(
                g.nodes[p]["kind"] == "supplier" for p in g.predecessors(n)):
            c = "#e6550d"
        node_colours.append(c)
    # Spread each column evenly over the same height so labels don't overlap
    for lay in (0, 1, 2):
        col = sorted([n for n in g.nodes if g.nodes[n]["layer"] == lay], key=str)
        for i, n in enumerate(col):
            y = 1 - 2 * (i + 0.5) / len(col)
            pos[n] = (lay * 1.0, y)

    fig, ax = plt.subplots(figsize=(14, 10))
    nx.draw_networkx_edges(g, pos, ax=ax, alpha=0.3, arrows=False)
    nx.draw_networkx_nodes(g, pos, ax=ax, node_color=node_colours, node_size=300)
    for n, (x, y) in pos.items():
        a = g.nodes[n]
        if a["layer"] == 0:
            ax.text(x - 0.04, y, a["label"], ha="right", va="center", fontsize=9)
        elif a["layer"] == 2:
            ax.text(x + 0.04, y, n, ha="left", va="center", fontsize=9, fontweight="bold")
        else:
            ax.text(x, y + 0.035, n, ha="center", va="bottom", fontsize=8)
    ax.set_xlim(-0.9, 2.7)
    ax.set_title("Northbridge dependencies: important business services (left) → suppliers → "
                 "shared fourth parties (right)\nOrange = Tier 1 supplier; red = also a fourth party "
                 "other suppliers rely on", fontsize=11)
    ax.axis("off")
    plt.tight_layout()
    plt.savefig(FIGURES / "dependency_network.png", dpi=150)
    plt.close(fig)


def plot_blast_radius(blast, top=12):
    b = blast[blast["services_total"] > 0].head(top).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.barh(b["name"], b["services_direct"], color="#9ecae1", label="Directly")
    ax.barh(b["name"], b["services_via_others"], left=b["services_direct"],
            color="#e6550d", label="Through other suppliers")
    ax.set_xlabel("Important business services disrupted if this alone fails (of 6)")
    ax.set_title("Blast radius: services lost when a single supplier or fourth party fails")
    ax.legend(frameon=False, loc="lower right")
    plt.tight_layout()
    plt.savefig(FIGURES / "blast_radius.png", dpi=150)
    plt.close(fig)


def main():
    suppliers = load("supplier_tiers.csv")
    ibs = load("important_business_services.csv")
    g = build_graph(suppliers, ibs)

    deps = ibs_dependency_table(g, ibs)
    blast = blast_radius_table(g, suppliers)
    results = run_scenarios(g, ibs)

    deps.to_csv(DATA / "ibs_dependencies.csv", index=False)
    blast.to_csv(DATA / "blast_radius.csv", index=False)
    results.to_csv(DATA / "scenario_results.csv", index=False)
    FIGURES.mkdir(parents=True, exist_ok=True)
    plot_network(g)
    plot_blast_radius(blast)

    print("Dependencies per important business service:")
    print(deps[["ibs_id", "name", "direct_suppliers", "indirect_dependencies"]].to_string(index=False))
    print("\nBlast radius (top 8):")
    print(blast.head(8)[["name", "kind", "services_direct", "services_total",
                         "suppliers_relying_on_it", "hard_to_replace"]].to_string(index=False))
    print("\nScenario results:")
    print(results[["scenario", "service", "disruption_h", "tolerance_h", "breach"]]
          .to_string(index=False))
    print(f"\nTolerance breaches: {int(results['breach'].sum())} of {len(results)} service impacts")


if __name__ == "__main__":
    main()
