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
            load_flights_into_btree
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

def get_all_flights():
    with _lock:
        if _flights_btree is None:
            load_flights_into_btree()
        return {k: v for k, v in _flights_btree.traverse()}

