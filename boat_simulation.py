import osmnx as ox
import folium
import networkx as nx
from shapely.geometry import LineString, MultiLineString
from geopy.distance import geodesic

# 1. Download waterways (rivers, canals, streams)
tags = {"waterway": True}
gdf = ox.features_from_place("Kolkata, India", tags)

# 2. Filter for lines only
lines = []
for geom in gdf.geometry:
    if isinstance(geom, LineString):
        lines.append(list(geom.coords))
    elif isinstance(geom, MultiLineString):
        for line in geom:
            lines.append(list(line.coords))

# 3. Build a graph from waterways
G = nx.Graph()
for coords in lines:
    for i in range(len(coords) - 1):
        p1, p2 = coords[i], coords[i+1]
        dist = geodesic((p1[1], p1[0]), (p2[1], p2[0])).meters
        G.add_edge(p1, p2, weight=dist)

# 4. Define start and end points (lat, lon)
start = (22.553492144733266, 88.29131128169527)
end   = (22.590708551199345, 88.34829250243335)

# Find nearest nodes in waterway graph
def nearest_node(G, point):
    min_dist = float("inf")
    nearest = None
    for n in G.nodes:
        d = geodesic(point, (n[1], n[0])).meters
        if d < min_dist:
            min_dist = d
            nearest = n
    return nearest

orig = nearest_node(G, start)
dest = nearest_node(G, end)

# 5. Compute shortest path on water graph
path = nx.shortest_path(G, orig, dest, weight="weight")

# 6. Plot on Folium
m = folium.Map(location=start, zoom_start=13)
folium.Marker(start, popup="Start", icon=folium.Icon(color="green")).add_to(m)
folium.Marker(end, popup="End", icon=folium.Icon(color="red")).add_to(m)

# Draw route
path_coords = [(lat, lon) for lon, lat in path]
folium.PolyLine(path_coords, color="blue", weight=4).add_to(m)

m.save("water_route.html")
print("Waterway route saved as water_route.html")






# #   waypoint  7

import numpy as np

# Generate waypoints along the actual path
def generate_path_waypoints(path_coords, num_points=50):
    total_points = len(path_coords)
    idxs = np.linspace(0, total_points - 1, num_points + 2, dtype=int)
    return [path_coords[i] for i in idxs]

# Use path-based waypoints
waypoints = generate_path_waypoints(path_coords, num_points=7)

print(waypoints)


import matplotlib.pyplot as plt
import time
import math


# Boat position starts at first waypoint
boat_lat, boat_lon = waypoints[0]
path = [(boat_lat, boat_lon)]  # store path history

# Movement step size (like speed)
step = 0.0005

def distance(lat1, lon1, lat2, lon2):
    """Calculate simple Euclidean distance in degrees."""
    return math.sqrt((lat2 - lat1)**2 + (lon2 - lon1)**2)

def move_towards(lat1, lon1, lat2, lon2, step):
    """Move a small step from (lat1, lon1) towards (lat2, lon2)."""
    dx = lat2 - lat1
    dy = lon2 - lon1
    dist = math.sqrt(dx*dx + dy*dy)
    if dist < step:
        return lat2, lon2
    return lat1 + (dx/dist)*step, lon1 + (dy/dist)*step

# Plot setup
plt.ion()
fig, ax = plt.subplots()
ax.set_title("Boat Navigation Simulation")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")

# Draw waypoints
wps_x = [wp[1] for wp in waypoints]
wps_y = [wp[0] for wp in waypoints]
ax.plot(wps_x, wps_y, "ro--", label="Waypoints")

# Boat marker (wrapped in lists)
boat_plot, = ax.plot([boat_lon], [boat_lat], "bo", markersize=10, label="Boat")
ax.legend()

# Simulation loop
for wp in waypoints[1:]:
    target_lat, target_lon = wp
    while distance(boat_lat, boat_lon, target_lat, target_lon) > 0.0005:
        boat_lat, boat_lon = move_towards(boat_lat, boat_lon, target_lat, target_lon, step)
        path.append((boat_lat, boat_lon))

        # Update boat position on plot (must pass lists)
        boat_plot.set_xdata([boat_lon])
        boat_plot.set_ydata([boat_lat])

        # Draw path trail
        ax.plot([p[1] for p in path], [p[0] for p in path], "b-")

        plt.pause(0.1)  # simulate delay like GPS
    print(f"✅ Reached waypoint: {wp}")

print("🎉 Destination Reached!")
plt.ioff()
plt.show()



