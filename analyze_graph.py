import sys
import os
from collections import defaultdict

sys.path.append(os.getcwd())

from data.flights_data import get_all_flights

def analyze_connectivity():
    print("Analyzing flight connectivity...")
    flights = get_all_flights()
    
    adj_list = defaultdict(list)
    in_degree = defaultdict(int)
    out_degree = defaultdict(int)
    cities = set()
    
    for flight in flights.values():
        origin = flight['origin']
        destination = flight['destination']
        cities.add(origin)
        cities.add(destination)
        
        adj_list[origin].append(destination)
        out_degree[origin] += 1
        in_degree[destination] += 1
        
    print(f"\nTotal cities: {len(cities)}")
    print(f"Total flights: {len(flights)}")
    
    print("\nCities with NO outgoing flights (Dead ends):")
    dead_ends = [city for city in cities if out_degree[city] == 0]
    for city in sorted(dead_ends):
        print(f"  - {city}")
        
    print("\nCities with NO incoming flights (Sources):")
    sources = [city for city in cities if in_degree[city] == 0]
    for city in sorted(sources):
        print(f"  - {city}")

    print("\nCities with low connectivity (<= 1 outgoing flight):")
    low_connectivity = [city for city in cities if out_degree[city] <= 1]
    for city in sorted(low_connectivity):
        print(f"  - {city} (Out: {out_degree[city]}, In: {in_degree[city]})")

if __name__ == "__main__":
    analyze_connectivity()
