import heapq

class Graph:
    def __init__(self):
        self.adj_list = {}

    def _normalize(self, name):
        return name.strip().lower()

    def add_edge(self, origin, destination, weight, flight_data):
        origin_key = self._normalize(origin)
        dest_key = self._normalize(destination)
        
        if origin_key not in self.adj_list:
            self.adj_list[origin_key] = []
        if dest_key not in self.adj_list:
            self.adj_list[dest_key] = []
            
        self.adj_list[origin_key].append({
            'destination': dest_key,
            'original_destination': destination,
            'weight': weight,
            'flight_data': flight_data
        })

    def dijkstra(self, start_node, end_node):
        start_key = self._normalize(start_node)
        end_key = self._normalize(end_node)
        
        if start_key not in self.adj_list or end_key not in self.adj_list:
            return None, float('inf')

        # Priority queue: (total_weight, tie_breaker, current_node_key, path)
        # We add a tie_breaker to avoid comparing paths (lists of dicts) which raises TypeError
        import itertools
        counter = itertools.count()
        pq = [(0, next(counter), start_key, [])]
        visited = set()
        
        while pq:
            current_weight, _, current_node_key, path = heapq.heappop(pq)
            
            if current_node_key in visited:
                continue
            visited.add(current_node_key)
            
            if current_node_key == end_key:
                return path, current_weight
            
            if current_node_key in self.adj_list:
                for neighbor in self.adj_list[current_node_key]:
                    dest_key = neighbor['destination']
                    if dest_key not in visited:
                        new_weight = current_weight + neighbor['weight']
                        new_path = path + [neighbor['flight_data']]
                        heapq.heappush(pq, (new_weight, next(counter), dest_key, new_path))
                        
        return None, float('inf')
