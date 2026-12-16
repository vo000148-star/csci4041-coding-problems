'''
Djikstra's algorithm on a real street network using OpenStreetMap via OSMnx

 First, run command in terminal : pip install osmnx networkx folium
   osmnx : connets to OpenStreetMap to get real-world street networks as python data
   networkx : gives underlying graph structure (nodes=intersections + edges=road segments) that osmnx uses to store roads
   folium : interactive HTML map with pins and route lines

scikit-learn : required by osmnx.nearest_nodes on an unprojected graph

 Run code : run command in terminal : py dijkstra_imp.py 
 Open route : Open your_optimized_route.html file to view route in web browser

'''

import heapq # built-in binary heap, used as the priority queue
import osmnx as ox
import folium

def travel_time_weight(edge_data):
    '''
    Cost of one road segment (edge) in seconds
    Made as a separate function to allow for real-world modifications, i.e. traffic, avoiding highways


    osmnx fills travel_time with add_edge_travel_times()
    '''
    return edge_data['travel_time']

def dijkstra(graph, start_node, end_node, weight=travel_time_weight):
    """
    Dijkstra's algorithm on an OSMnx MultiDiGraph.

    Returns a dict:
        path : list of node ids, start to end (but empty if unreachable)
        edges : list of (u, v, key) used to draw geometry
        cost : total cost (float 'inf' if unreachable)
        
    """
    
    # Priority queue, stores tuples of (cumulative_cost, current_node)
    pq = [(0, start_node)]
    distances = {node: float('inf') for node in graph.nodes}
    distances[start_node] = 0
    previous = {node: None for node in graph.nodes}

    settled = 0

    while pq:
        current_dist, current_node = heapq.heappop(pq)
        
        # if cheaper route to this node was already processsed
        # (heapq lacks a decrease key so push duplicates and skip them here)
        if current_dist > distances[current_node]:
            continue

        settled += 1

        # Stop early once we reach the destination
        if current_node == end_node:
            break
        
        # Explore neighboring intersections
        # graph[u] yields successors only, so one-way streets are included
        for neighbor, parallel_edges in graph[current_node].items():
            # MultiDiGraphs can have multiple edges between two nodes; 
            # pick the fastest/shortest (cheapest) and store as key
            # edge_data = min(edge_dict.values(), key=lambda x: x.get('travel_time', x.get('length', 1)))
            # weight = edge_data.get('travel_time', edge_data.get('length', 1))

            key, data = min(parallel_edges.items(), key=lambda kv: weight(kv[1]))
            new_dist = current_dist + weight(data)
            
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = (current_node, key)
                heapq.heappush(pq, (new_dist, neighbor))

    # unreachable destination: report it intead of returning a bogus 1 node path
    if distances[end_node] == float('inf'):
        return {'path': [], 'edges': [], 'cost': float('inf')}

    # Reconstruct the path from end to start
    path, edges = [end_node], []
    curr = end_node
    while previous[curr] is not None:
        parent, key = previous[curr]
        edges.append((parent, curr, key))
        path.append(parent)
        curr = parent
    path.reverse()
    edges.reverse()
    
    return {'path': path, 'edges': edges, 'cost': distances[end_node]}

def route_to_latlon(graph, route_edges):
    '''
    Converts chosen edges to (lat, lon) coordinate points, following real road curvature when OSM provides an edge that is not a non-staight line
    '''
    points = []
    for u, v, key in route_edges:
        data = graph.get_edge_data(u, v, key)
        if 'geometry' in data:
            seg = [(lat, lon) for lon, lat in data['geometry'].coords]
        else:
            seg = [(graph.nodes[u]['y'], graph.nodes[u]['x']),
                   (graph.nodes[v]['y'], graph.nodes[v]['x'])]

        if points and points[-1] == seg[0]:
            seg = seg[1:] # avoid duplicating shared node
        points.extend(seg)
        
    return points

def main():
    #############################################
    ############################################# INPUT YOUR START AND DESTINATION HERE
    # 1. Initialize start and destination as (lat, lon) coordinates where lat=y and long=x
    orig_coords = (44.9796036991247, -93.27610006444378) # Target Center, copied from Google Maps 
    dest_coords = (44.97380169317084, -93.25756423746213) # U.S. Stadium, copied from Google Maps
    #############################################
    #############################################
    
    center = ((orig_coords[0] + dest_coords[0]) / 2, (orig_coords[1] + dest_coords[1]) / 2)
    
    # Download a real drivable street network (e.g., Downtown Minneapolis) around midpoint of the trip
    place = "Downtown West, Minneapolis, Minnesota, US"
    print(f"Downloading street network for {place}...")
    G = ox.graph_from_point(center, dist=2500, network_type="drive") # osmnx should get real street intersections and roads for downtown Minneapolis from OpenStreetMap
    
    # keep only strongly connected nodes so every node  can be reached despite one-way streets
    G = ox.truncate.largest_component(G, strongly=True)
    
    # Add speed and travel time weights to every road segment
    G = ox.add_edge_speeds(G) # fill missing speeds from rad type
    G = ox.add_edge_travel_times(G) # seconds = length / speed
    
    
    # 2. GPS points to the nearest street intersections (graph nodes, X=lon, y=lat)
    orig_node = ox.nearest_nodes(G, X=orig_coords[1], Y=orig_coords[0])
    dest_node = ox.nearest_nodes(G, X=dest_coords[1], Y=dest_coords[0])
    
    # 3. Calculate the fastest route using Dijkstra function
    result = dijkstra(G, orig_node, dest_node)
    if not result['path']:
        print('No route found between these points.')
        return
    
    print(f'Route found. {len(result["path"])} intersections. ' 
          f'\nEstimated time: {result["cost"]:.1f} seconds')

    # 4. Validate against NetworkX's reference implementation
    import networkx as nx
    ref = nx.shortest_path_length(G, orig_node, dest_node, weight="travel_time")
    print(f"NetworkX reference: {ref:.1f} s . Match: {abs(ref - result['cost']) < 1e-6}")
    
    # 5. Map: Pins on the start/destination intersections with djikstra's route drawn (similar to what the Google Maps route really uses)
    route_pts = route_to_latlon(G, result["edges"])
    m = folium.Map(location=center, zoom_start=15, 
                   tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
                   attr="Tiles © Esri",) 
    folium.Marker(route_pts[0], popup="Start", icon=folium.Icon(color="green")).add_to(m)
    folium.Marker(route_pts[-1], popup="Destination", icon=folium.Icon(color="red")).add_to(m)
    folium.PolyLine(route_pts, color="blue", weight=5, opacity=0.8).add_to(m)
    m.save("my_route.html")
    print("Saved interactive map to my_route.html (open it in a browser)")

if __name__ == "__main__":
    main()
