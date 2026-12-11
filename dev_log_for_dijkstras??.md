idea from: https://gist.github.com/rickkk856/6eb2083ab376868c03752fd9d7f7ae62

Dijkstra’s algorithm finds the shortest path by always exploring the cheapest unvisited intersection next, gradually expanding outward from the start until it hits the destination.

3 data structures in dijkstra():
  1. distances (The Scoreboard): A dictionary tracking the fastest known travel time from the start to every intersection. At the beginning, the start node is set to 0 seconds, and every other intersection is set to infinity (float('inf')).
  2. pq (The Priority Queue): A list managed by Python's heapq module that stores (cumulative_seconds, intersection_id) pairs. heapq.heappop(pq) automatically pulls out whichever intersection currently has the lowest total travel time.
  3. previous (The Breadcrumb Trail): A dictionary that records which intersection you came from whenever you find a faster way to reach a neighbor (previous[neighbor] = current_node).

Search Loop:

1. Pick the closest node: Pull the intersection with the lowest travel time from pq.
2. Check if finished: If that intersection is end_node, stop searching early.
3. Check all outgoing roads: Loop through every neighboring intersection connected by a road. Calculate new_time = current_time + road_travel_time.
4. Update if faster: If new_time is faster than the time currently saved in distances[neighbor], update distances[neighbor], record current_node in previous[neighbor], and push (new_time, neighbor) into pq.
5. Rebuild the route: Once the loop ends, start at end_node and follow the previous dictionary backward (end -> ... -> start), then reverse the list to get the final turn-by-turn path.

