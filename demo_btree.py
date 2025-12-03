from data.BTree import BTree
import random

def demo_btree():
    print("=== B-Tree Demonstration ===")
    
    # 1. Create a B-Tree
    print("\n1. Creating a B-Tree with minimum degree t=3")
    btree = BTree(t=3)
    
    # 2. Insert Data
    print("\n2. Inserting data...")
    test_data = {
        "FL900": {"origin": "City A", "destination": "City B"},
        "FL200": {"origin": "City B", "destination": "City C"},
        "FL100": {"origin": "City C", "destination": "City A"},
        "FL400": {"origin": "City A", "destination": "City C"},
        "FL500": {"origin": "City B", "destination": "City A"},
        "FL600": {"origin": "City C", "destination": "City B"},
        "FL700": {"origin": "City A", "destination": "City D"},
        "FL800": {"origin": "City D", "destination": "City A"},
        "FL300": {"origin": "City D", "destination": "City B"},
        "FL999": {"origin": "City B", "destination": "City D"}
    }
    
    for code, data in test_data.items():
        print(f"   Inserting {code}: {data}")
        btree.insert(code, data)
        
    # 3. Search Data
    print("\n3. Searching data...")
    search_keys = ["FL100", "FL500", "FL999", "FL500"]
    for key in search_keys:
        result = btree.search(key)
        if result:
            print(f"   Found {key}: {result}")
        else:
            print(f"   {key} not found.")
            
    # 4. Traverse Data
    print("\n4. Traversing B-Tree (In-order)...")
    all_items = btree.traverse()
    for key, value in all_items:
        print(f"   {key}: {value}")
        
    print("\n=== Demonstration Complete ===")

if __name__ == "__main__":
    demo_btree()
