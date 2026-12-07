# run command in terminal : pip install osmnx networkx folium
  # osmnx : connets to OpenStreetMap to get real-world street networks as python data
  # networkx gives underlying graph structure (nodes + edges) that osmnx uses to store roads
  # folium : makes an interactive HTML map with pins and route lines

import heapq # built-in priority queue
import osmnx as ox
import folium

def dijkstra(graph, start_node, end_node):
    """Custom Dijkstra's algorithm on an OSMnx MultiDiGraph."""
    # Priority queue pq stores tuples of (cumulative_cost, current_node)
    pq = [(0, start_node)]
    distances = {node: float('inf') for node in graph.nodes}
    distances[start_node] = 0
    previous = {node: None for node in graph.nodes}

    while pq:
        current_dist, current_node = heapq.heappop(pq)

        # Stop early once we reach the destination
        if current_node == end_node:
            break

        if current_dist > distances[current_node]:
            continue

        # Explore neighboring intersections
        for neighbor, edge_dict in graph[current_node].items():
            # MultiDiGraphs can have multiple edges between two nodes; pick the fastest/shortest
            edge_data = min(edge_dict.values(), key=lambda x: x.get('travel_time', x.get('length', 1)))
            weight = edge_data.get('travel_time', edge_data.get('length', 1))

            distance = current_dist + weight
            if distance < distances[neighbor]:
                distances[neighbor] = distance
                previous[neighbor] = current_node
                heapq.heappush(pq, (distance, neighbor))

    # Reconstruct the path from end to start
    path = []
    curr = end_node
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()

    return path, distances[end_node]

# 1. Download a real drivable street network (e.g., Downtown Minneapolis)
place = "Downtown West, Minneapolis, Minnesota, USA"
print(f"Downloading street network for {place}...")
G = ox.graph_from_place(place, network_type="drive") # osmnx should get real street intersections and roads for downtown Minneapolis from OpenStreetMap

# Add speed and travel time weights to every road segment
G = ox.add_edge_speeds(G)
G = ox.add_edge_travel_times(G)

# 2. Pick two GPS coordinates (Origin -> Destination)
orig_coords = (44.9815, -93.2750)  # Near Target Center
dest_coords = (44.9735, -93.2610)  # Near U.S. Bank Stadium

# GPS points to the nearest street intersections (graph nodes)
orig_node = ox.nearest_nodes(G, X=orig_coords[1], Y=orig_coords[0])
dest_node = ox.nearest_nodes(G, X=dest_coords[1], Y=dest_coords[0])

# 3. Calculate the fastest route using Dijkstra function
route, total_seconds = dijkstra(G, orig_node, dest_node)
print(f"Route found. Nodes visited: {len(route)} | Estimated time: {total_seconds:.1f} seconds")

# 4. Plot the route on an interactive Leaflet/OpenStreetMap HTML file
route_coords = [(G.nodes[node]['y'], G.nodes[node]['x']) for node in route]
m = folium.Map(location=orig_coords, zoom_start=15)

# Interactive map should show a green start pin, a red destination pin, and a blue line tracing the fastest driving route
folium.Marker(orig_coords, popup="Start", icon=folium.Icon(color="green")).add_to(m)
folium.Marker(dest_coords, popup="Destination", icon=folium.Icon(color="red")).add_to(m)
folium.PolyLine(route_coords, color="blue", weight=5, opacity=0.8).add_to(m)

# Creates a new file my_route in same folder
m.save("my_route.html")
print("Saved interactive map to my_route.html")

# Clicking on folder should open an interactive map in web browser
