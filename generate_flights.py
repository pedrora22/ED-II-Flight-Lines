import json
import random

# Load existing flights to get cities
with open('data/flights.json', 'r') as f:
    existing_flights = json.load(f)

cities = set()
for flight in existing_flights.values():
    cities.add(flight['origin'])
    cities.add(flight['destination'])

cities = sorted(list(cities))
print(f"Found {len(cities)} cities: {cities}")

# Generate full mesh flights
new_flights = {}
flight_counter = 1000

plane_models = ["Boeing 737", "Airbus A320", "Embraer E195", "ATR 72", "Airbus A319", "Boeing 777", "Embraer E190"]

for origin in cities:
    for destination in cities:
        if origin == destination:
            continue
            
        flight_code = f"FL{flight_counter}"
        flight_counter += 1
        
        # Determine approximate distance (simplified logic or random for now as we don't have a full distance matrix)
        # In a real app, we'd calculate based on coordinates. Here we'll just randomize reasonable values.
        distance = random.randint(200, 3000)
        
        # Determine price based on distance
        price = 100 + (distance * 0.5) + random.randint(-50, 50)
        
        # Select plane model
        plane = random.choice(plane_models)
        
        # Determine seats
        seats = random.randint(50, 200)
        
        new_flights[flight_code] = {
            "origin": origin,
            "destination": destination,
            "airline_miles": distance,
            "plane_model": plane,
            "price": round(price, 2),
            "available_seats": seats
        }

# Write back to file
with open('data/flights.json', 'w') as f:
    json.dump(new_flights, f, indent=4)

print(f"Generated {len(new_flights)} flights.")
