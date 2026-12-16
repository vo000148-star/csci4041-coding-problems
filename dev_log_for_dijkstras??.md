Dev Blog
Concept and plan [Commit: Dec 6, 2026]
Goal: implement Djikstra’s algorithm for a real application. I chose driving directions taking real road data, inspired by this repo on git that took data from OSRM (open source routing machine). The learning objective was figuring out how real data forces changes to the algorithm. Key tools/packages I discovered: osmnx for data, networkx for graph type, folium for the map, and heapq for the priority queue.
First draft [Commit: Dec 7, 2026]
The first version made a route with pins and a blue line in the browser, so the main djikstra’s loop was correct, though there were many bugs.
All route lines were straight segments, so some cut across blocks instead of following curved roads
Weight lookup switched to travel_time instead of length to avoid mixing seconds with meters
Background map was covered in ‘API key required’ messages and it turned out that the data license and tile license were apparently separate issues

Modifications [Commit: Dec 10, 2026]
Changes to algorithm that using real road data required:
Multigraph edges: OSMnx returns a MultiDiGraph so 2 intersections can be joined by several parallel roads. The algorithm picks the cheapest and then stores which one (its key) so the exact road can be drawn later
One-way roads: iterating graph[node] yields outgoing roads, which includes one-way roads
Weights: costs were travel time in seconds, not distance
Strongly-connected roads/nodes only: Because of one-way roads, some nodes couldn’t be reached by others, so the graph was adjusted (osmnx.truncate.largest_component(G, strongly=True))
Unreachable destinations: original code returned a 1 node path as having infinite cost but it now returns an empty path and prints “No route found between these points.”

Fixing more bugs, map tile, and validating shortest path functionality [Commit: Dec 16, 2026]
Check for Unreachable routes inside the djikstra while loop: Took an embarrassingly long time to notice that the check for an infinite distance was indented inside the while loop, so it ran on the very first iteration before the search had found anything, and would always report no route. This fix was to move it after the loop.
Wrong value pushed on heap: Originally pushed the entire distances dictionary instead of the new cost, making queue ordering pointless. Fix was to push new_dist instead.
Longitude sign error: Somehow had - -93.25756423746213) typed in my destination coordinates, which made a destination pin on the other side of the world (not seen on the map though).
osmnx.graph_from_point instead of osmnx.graph_from_polygon: originally downloaded a downtown west polygon that excluded the stadium itself, which is in downtown east. Fix was to download a radius around the midpoint of the start-destination points.
Correct drawn route but blank background: Found that OpenStreetMap’s tile servers block requests with no Referer header, which was what the original code opened by double-clicking sent. Fix was to include Esri’s tile URL as one of the parameters in folium.Map()
Validation of shortest path: Original program compared its result with nx.shortest_path_length(..., weight=’travel_time’) after every run. To test the algorithm separately from map data, at the end of main(), it was instead compared against NetworkX on random directed multigraphs with parallel edges

Reflection and extra comments
Extra configuration could include using a pluggable weight function to track traffic by time of day; otherwise, the outputted estimated time is approximate to the travel time reported by Google Maps. Figuring out djikstra’s while loop and producing the route took a lot of time, but the hardest application-specific problem was connectivity. Because of one-way streets, some interactions don’t reach others, so I had to trim the graph as well as handle unreachable destinations instead of returning a bogus one-node path. Most confusing bugs include: the misplaced check that always returned “no route”, wrong value pushed onto heap, and all the syntax errors, especially spelling djikstra correctly. One debugging practice I would’ve done differently is adding the validation against a trusted reference from the start and then printing intermediate values (like my settled count variable) along the way, and also perhaps starting with a smaller graph.
