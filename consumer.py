import networkx as nx

class CityGraph:
    def __init__(self):
        self.graph = nx.Graph()
        
        # Add nodes with positions for visualization (x, y) coordinates
        self.nodes_data = {
            'Ambulance': {'pos': (10, 50), 'type': 'ambulance'},
            'A': {'pos': (30, 50), 'type': 'intersection'},
            'B': {'pos': (50, 80), 'type': 'intersection'},
            'C': {'pos': (50, 20), 'type': 'intersection'},
            'D': {'pos': (70, 80), 'type': 'intersection'},
            'E': {'pos': (70, 20), 'type': 'intersection'},
            'H1': {'pos': (90, 80), 'type': 'hospital', 'load': 20},
            'H2': {'pos': (90, 20), 'type': 'hospital', 'load': 20}
        }
        
        for node, data in self.nodes_data.items():
            self.graph.add_node(node, **data)
            
        # Base edges with default weights
        self.edges_data = [
            ('Ambulance', 'A', 2),
            ('A', 'B', 4),
            ('A', 'C', 4),
            ('B', 'D', 3),
            ('C', 'E', 3),
            ('B', 'C', 5), # cross road
            ('D', 'E', 6), # cross road
            ('D', 'H1', 2),
            ('E', 'H2', 2),
            ('C', 'H2', 6)
        ]
        
        for u, v, w in self.edges_data:
            self.graph.add_edge(u, v, weight=w, base_weight=w)

    def update_traffic(self, u, v, new_weight):
        if self.graph.has_edge(u, v):
            self.graph[u][v]['weight'] = new_weight

    def update_hospital_load(self, hospital, new_load):
        if self.graph.has_node(hospital):
            self.graph.nodes[hospital]['load'] = new_load

    def get_best_route(self, start_node='Ambulance'):
        hospitals = [n for n, d in self.graph.nodes(data=True) if d.get('type') == 'hospital']
        best_route = None
        min_total_cost = float('inf')
        
        for h in hospitals:
            try:
                # Travel time
                path_length = nx.shortest_path_length(self.graph, start_node, h, weight='weight')
                path = nx.shortest_path(self.graph, start_node, h, weight='weight')
                
                # Penalty based on hospital load (1 unit of load = 0.2 time penalty)
                hospital_load = self.graph.nodes[h].get('load', 0)
                load_penalty = hospital_load * 0.2 
                
                total_cost = path_length + load_penalty
                
                if total_cost < min_total_cost:
                    min_total_cost = total_cost
                    best_route = {
                        'hospital': h,
                        'path': path,
                        'travel_time': round(path_length, 2),
                        'hospital_load': hospital_load,
                        'total_cost': round(total_cost, 2)
                    }
            except nx.NetworkXNoPath:
                continue
                
        return best_route
        
    def get_graph_state(self):
        nodes = [{'id': n, **d} for n, d in self.graph.nodes(data=True)]
        edges = [{'source': u, 'target': v, 'weight': round(d['weight'], 2)} for u, v, d in self.graph.edges(data=True)]
        return {'nodes': nodes, 'edges': edges}
