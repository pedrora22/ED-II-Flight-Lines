from data.BTree import BTree
import json
import os
import threading

FLIGHTS_FILE = os.path.join(os.path.dirname(__file__), 'flights.json')

_flights_btree = None
_lock = threading.RLock()

def load_flights_into_btree():
    global _flights_btree
    with _lock:
        _flights_btree = BTree(t=4)
        if os.path.exists(FLIGHTS_FILE):
            with open(FLIGHTS_FILE, 'r') as f:
             flights = json.load(f)
             for code, data in flights.items():
                 _flights_btree.insert(code, data)

def find_flight_by_code(code):
    with _lock:
        if _flights_btree is None:
            load_flights_into_btree()
        return _flights_btree.search(code)
    
def save_flight_data(code, origin, destination, airline_miles, plane_model, price, available_seats):
    global _flights_btree
    with _lock:
        
        if _flights_btree is None:
            load_flights_into_btree()

        if _flights_btree.search(code) is not None:
            raise ValueError(f"O voo com código {code} já existe!")

        _flights_btree.insert(code, {
            'origin': origin,
            'destination': destination,
            'airline_miles': airline_miles,
            'plane_model': plane_model,
            'price': float(price),
            'available_seats': available_seats
        })

        flight_dict = {k: v for k, v in _flights_btree.traverse()}
        with open(FLIGHTS_FILE, 'w') as f:
            json.dump(flight_dict, f, indent=4)
    return True

def delete_flight_data(code):
    global _flights_btree
    with _lock:

        if not os.path.exists(FLIGHTS_FILE):
            return False
        with open(FLIGHTS_FILE, 'r') as f:
            flights = json.load(f)
        if code not in flights:
            return False
        del flights[code]
        with open(FLIGHTS_FILE, 'w') as f:
            json.dump(flights, f, indent=4)

        load_flights_into_btree()
    return True

def update_available_seats(code):
    global _flights_btree
    with _lock:

        if not os.path.exists(FLIGHTS_FILE):
            return False

        with open(FLIGHTS_FILE, 'r') as f:
            flights = json.load(f)

        if code not in flights:
            return False
        if flights[code]['available_seats'] <= 0:
            return False
        
        flights[code]['available_seats']-=1
        with open(FLIGHTS_FILE, 'w') as f:
            json.dump(flights, f, indent=4)

        load_flights_into_btree()

def update_flights_datas(code, data, new_value):
    global _flights_btree
    with _lock:

        data = str(data)

        if not os.path.exists(FLIGHTS_FILE):
            return False

        with open(FLIGHTS_FILE, 'r') as f:
            flights = json.load(f)

        if code not in flights:
            return False
        if flights[code][data] <= 0:
            return False
        
        flights[code][data] = new_value
        with open(FLIGHTS_FILE, 'w') as f:
            json.dump(flights, f, indent=4)

        load_flights_into_btree()

def there_is_available_seats(code):
    with _lock:

        if not os.path.exists(FLIGHTS_FILE):
            return False

        with open(FLIGHTS_FILE, 'r') as f:
            flights = json.load(f)

        if code not in flights:
            return False
        
        if flights[code]['available_seats'] <= 0:
            return False
        else:
            return True

def search_flights(origin=None, destination=None):
    with _lock:
        if _flights_btree is None:
            load_flights_into_btree()
        
        all_flights = {k: v for k, v in _flights_btree.traverse()}
        
        if not origin and not destination:
            return all_flights

        filtered_flights = {}
        for code, data in all_flights.items():
            origin_match = True
            if origin and origin.lower() not in data['origin'].lower():
                origin_match = False
            
            destination_match = True
            if destination and destination.lower() not in data['destination'].lower():
                destination_match = False
            
            if origin_match and destination_match:
                filtered_flights[code] = data
                
        return filtered_flights

from data.Graph import Graph

def get_all_flights():
    with _lock:
        if _flights_btree is None:
            load_flights_into_btree()
        return {k: v for k, v in _flights_btree.traverse()}

def build_flight_graph():
    with _lock:
        if _flights_btree is None:
            load_flights_into_btree()
        
        graph = Graph()
        all_flights = {k: v for k, v in _flights_btree.traverse()}
        
        for code, data in all_flights.items():
            # Add flight code to data for reference
            flight_data = data.copy()
            flight_data['code'] = code
            graph.add_edge(data['origin'], data['destination'], data['airline_miles'], flight_data)
            
        return graph


CITY_COORDINATES = {
    "São Paulo (GRU)": (-23.4356, -46.4731),
    "Rio de Janeiro (SDU)": (-22.9111, -43.1631),
    "Belo Horizonte (CNF)": (-19.6244, -43.9719),
    "Salvador (SSA)": (-12.9086, -38.3225),
    "Porto Alegre (POA)": (-29.9939, -51.1711),
    "São Paulo (CGH)": (-23.6261, -46.6564),
    "Brasília (BSB)": (-15.8697, -47.9172),
    "Fortaleza (FOR)": (-3.7763, -38.5323),
    "Curitiba (CWB)": (-25.5327, -49.1747),
    "Florianópolis (FLN)": (-27.6701, -48.5472),
    "Recife (REC)": (-8.1263, -34.9230),
    "Fernando de Noronha (FEN)": (-3.8550, -32.4244),
    "Manaus (MAO)": (-3.0359, -60.0464),
    "Belém (BEL)": (-1.3847, -48.4789),
    "Rio de Janeiro (GIG)": (-22.8089, -43.2436),
    "Vitória (VIX)": (-20.2581, -40.2864),
    "Goiânia (GYN)": (-16.6323, -49.2145),
    "Cuiabá (CGB)": (-15.6530, -56.1172),
    "Campo Grande (CGR)": (-20.4695, -54.6703),
    "Natal (NAT)": (-5.9114, -35.2477),
    "São Luís (SLZ)": (-2.5869, -44.2361),
    "Teresina (THE)": (-5.0606, -42.8244),
    "Maceió (MCZ)": (-9.5108, -35.7917),
    "Aracaju (AJU)": (-10.9844, -37.0703),
    "João Pessoa (JPA)": (-7.1483, -34.9503),
    "Foz do Iguaçu (IGU)": (-25.5977, -54.4870),
    "Navegantes (NVT)": (-26.8800, -48.6514),
    "Uberlândia (UDI)": (-18.8836, -48.2253),
    "Londrina (LDB)": (-23.3336, -51.1300),
    "Ribeirão Preto (RAO)": (-21.1364, -47.7767),
    "Palmas (PMW)": (-10.2956, -48.3578),
    "Porto Velho (PVH)": (-8.7105, -63.9028),
    "Rio Branco (RBR)": (-9.8683, -67.8981),
    "Boa Vista (BVB)": (2.8414, -60.6922),
    "Macapá (MCP)": (0.0506, -51.0722),
    "Santarém (STM)": (-2.4231, -54.7931)
}

def get_city_coordinates(city_name):
    """Returns (lat, lon) for a given city name, or None if not found."""
    # Try exact match first
    if city_name in CITY_COORDINATES:
        return CITY_COORDINATES[city_name]
    
    # Try partial match (e.g. ignoring airport code)
    # This is a simple fallback; for production, better normalization is needed
    for city, coords in CITY_COORDINATES.items():
        if city.split('(')[0].strip() == city_name.split('(')[0].strip():
            return coords
            
    return None
