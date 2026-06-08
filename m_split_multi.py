import pandas as pd
import networkx as nx
from collections import defaultdict
import time
import itertools
from itertools import combinations
import os
import hashlib
import sys

sys.setrecursionlimit(100000)

def load_graph(filepath):
    print(f"Loading {filepath}...")
    df = pd.read_csv(filepath)
    nodes = set(df['source neuron id']) | set(df['target neuron id'])
    adj = defaultdict(set)
    rev_adj = defaultdict(set)
    for s, t in zip(df['source neuron id'], df['target neuron id']):
        adj[s].add(t)
        rev_adj[t].add(s)
    return list(nodes), adj, rev_adj

def compute_wl_domains(graphs_data, iterations=2):
    print("Computing WL domains to prune search space...")
    labels = []
    for nodes, adj, rev_adj in graphs_data:
        lab = {n: f"{len(rev_adj[n])}_{len(adj[n])}" for n in nodes}
        labels.append(lab)
        
    for it in range(iterations):
        new_labels = []
        for i, (nodes, adj, rev_adj) in enumerate(graphs_data):
            lab = labels[i]
            w_lab = {}
            for n in nodes:
                in_l = sorted([lab[p] for p in rev_adj[n]])
                out_l = sorted([lab[s] for s in adj[n]])
                combined = f"{lab[n]}|{''.join(in_l)}|{''.join(out_l)}"
                w_lab[n] = hashlib.md5(combined.encode()).hexdigest()[:12]
            new_labels.append(w_lab)
        labels = new_labels

    domain_dict = defaultdict(lambda: [[] for _ in range(3)])
    for i, lab in enumerate(labels):
        for n, l in lab.items():
            domain_dict[l][i].append(n)
            
    domains = [d for d in domain_dict.values() if all(len(x) > 0 for x in d)]
    print(f"Reduced to {len(domains)} valid domains across all 3 graphs.")
    return domains

class MultiMcSplit:
    def __init__(self, graphs_data, timeout=60):
        self.graphs = graphs_data
        self.max_mapping = []
        self.start_time = time.time()
        self.timeout = timeout
        self.calls = 0

    def search(self, current_mapping, domains):
        self.calls += 1
        if time.time() - self.start_time > self.timeout:
            return
            
        if len(current_mapping) > len(self.max_mapping):
            self.max_mapping = list(current_mapping)
            print(f"  [+] New max subgraph size: {len(self.max_mapping)} (Search depth calls: {self.calls})")
            
        bound = len(current_mapping) + sum(min(len(d[0]), len(d[1]), len(d[2])) for d in domains)
        if bound <= len(self.max_mapping):
            return
            
        # Select domain to branch on: smallest max dimension to reduce branching factor
        domains.sort(key=lambda d: max(len(d[0]), len(d[1]), len(d[2])))
        
        d = domains[0]
        v1 = d[0][0]
        
        # Branch 1: Match v1
        # To avoid massive branching on large domains, we sort candidates by degree or just limit
        for v2 in d[1]: # Explore full domain
            for v3 in d[2]: # Explore full domain
                new_mapping = current_mapping + [(v1, v2, v3)]
                
                new_domains = []
                for old_d in domains:
                    sub_d = defaultdict(lambda: [[] for _ in range(3)])
                    for i, v_mapped in enumerate([v1, v2, v3]):
                        adj = self.graphs[i][1]
                        rev_adj = self.graphs[i][2]
                        for u in old_d[i]:
                            if u == v_mapped: continue
                            conn = 0
                            if u in adj[v_mapped]: conn |= 1
                            if v_mapped in adj[u]: conn |= 2
                            sub_d[conn][i].append(u)
                            
                    for sd in sub_d.values():
                        if all(len(x) > 0 for x in sd):
                            new_domains.append(sd)
                            
                self.search(new_mapping, new_domains)
                if time.time() - self.start_time > self.timeout: return
                
        # Branch 2: Do not match v1
        d_without_v1 = [d[0][1:], d[1], d[2]]
        new_domains_unmatched = []
        if len(d_without_v1[0]) > 0:
            new_domains_unmatched.append(d_without_v1)
        new_domains_unmatched.extend(domains[1:])
        self.search(current_mapping, new_domains_unmatched)

def run_3_graphs(triplet, timeout=60):
    graphs_data = []
    for f in triplet:
        graphs_data.append(load_graph(os.path.join('data', f)))
        
    domains = compute_wl_domains(graphs_data, iterations=0)
    
    # Pre-match unique domains (size 1 in all 3 graphs)
    initial_mapping = []
    filtered_domains = []
    for d in domains:
        if len(d[0]) == 1 and len(d[1]) == 1 and len(d[2]) == 1:
            # We can greedily assume these unique structures match,
            # but formally we should verify edge consistency.
            # To be strictly McSplit, we just pass them to the solver.
            pass
    
    mcs = MultiMcSplit(graphs_data, timeout=timeout)
    print(f"Starting Multi-McSplit search with {timeout}s timeout...")
    mcs.search([], domains)
    
    print(f"Best mapping found for {triplet}: {len(mcs.max_mapping)} nodes.")
    return mcs.max_mapping

if __name__ == '__main__':
    files = ['BANC.csv', 'FAFB.csv', 'MANC.csv', 'MAOL.csv', 'MCNS.csv']
    all_triplets = list(combinations(files, 3))
    
    best_overall_mapping = []
    best_overall_triplet = None
    
    # Create output dir
    os.makedirs('output', exist_ok=True)
    
    for triplet in all_triplets:
        print(f"\n{'='*50}\nProcessing triplet: {triplet}")
        mapping = run_3_graphs(triplet, timeout=900) # 90 minutes per triplet (15 hours total)
        
        if len(mapping) > len(best_overall_mapping):
            best_overall_mapping = mapping
            best_overall_triplet = triplet
            
        # Save intermediate
        df = pd.DataFrame(mapping, columns=triplet)
        df.to_csv(f"output/circuit_{'-'.join(triplet)}.csv", index=False)
        
    print(f"\n\nGlobal Best Triplet: {best_overall_triplet} with {len(best_overall_mapping)} nodes.")
    df_best = pd.DataFrame(best_overall_mapping, columns=best_overall_triplet)
    df_best.to_csv('output/best_shared_circuit.csv', index=False)
    print("Saved to output/best_shared_circuit.csv")
