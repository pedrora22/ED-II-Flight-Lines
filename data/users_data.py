from data.BTree import BTree
import json
import os
import threading

USERS_FILE = os.path.join(os.path.dirname(__file__), 'users.json')

_lock = threading.RLock()
_users_btree = None

def load_users_into_btree():
    global _users_btree
    with _lock:
        _users_btree = BTree(t=2)
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                users = json.load(f)
                for email, data in users.items():
                    _users_btree.insert(email, data)

def find_user_by_email(email):
    with _lock:
        if _users_btree is None:
            load_users_into_btree()
        return _users_btree.search(email)

def save_user_data(email, password, role, name=None, cpf=None):
    global _users_btree
    with _lock:
        if _users_btree is None:
            load_users_into_btree()
        
        user_data = {'password': password, 'role': role}
        if name:
            user_data['name'] = name
        if cpf:
            user_data['CPF'] = cpf
            
        _users_btree.insert(email, user_data)
        # Reescreve o arquivo inteiro com os dados da árvore
        users_dict = {k: v for k, v in _users_btree.traverse()}
        with open(USERS_FILE, 'w') as f:
            json.dump(users_dict, f, indent=4)
    return True

def delete_user_data(email):
    global _users_btree
    with _lock:
        if not os.path.exists(USERS_FILE):
            return False
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
        if email not in users:
            return False
        del users[email]
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=4)
        # Recarrega a árvore
        load_users_into_btree()
    return True

def update_user_data(code, data, new_value):
    global _users_btree
    with _lock:

        data = str(data)

        if not os.path.exists(USERS_FILE):
            return False

        with open(USERS_FILE, 'r') as f:
            users = json.load(f)

        if code not in users:
            return False
        if users[code][data] <= 0:
            return False
        
        users[code][data] = new_value
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=4)

        load_users_into_btree()

def get_all_users():
    with _lock:
        if _users_btree is None:
            load_users_into_btree()
        return {k: v for k, v in _users_btree.traverse()}

def search_users_by_name(name):
    with _lock:
        if _users_btree is None:
            load_users_into_btree()
        
        if not name:
            return get_all_users()

        search_results = {}
        all_users = {k: v for k, v in _users_btree.traverse()}
        for email, data in all_users.items():
            if name.lower() in email.lower():
                search_results[email] = data
        
        return search_results

def add_booked_flight(email, flight_code, miles, reservation_code):
    global _users_btree
    with _lock:
        if not os.path.exists(USERS_FILE):
            return False
            
        with open(USERS_FILE, 'r') as f:
            users = json.load(f)
            
        if email not in users:
            return False
            
        if 'booked_flights' not in users[email]:
            users[email]['booked_flights'] = []
            
        users[email]['booked_flights'].append({
            'code': flight_code,
            'miles': miles,
            'reservation_code': reservation_code
        })
        
        with open(USERS_FILE, 'w') as f:
            json.dump(users, f, indent=4)
            
        load_users_into_btree()
        return True
