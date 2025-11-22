import requests
import random

BASE_URL = "http://127.0.0.1:8000/products"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiQ29tcHV0ZXJTdG9yZUFQSSJ9.d54OA0jbWWzO8_CNiIPRXkQKl2GeGc0jAeuuabexRVY"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

VIDEO_CARDS = [
    {"name": "NVIDIA GeForce RTX 4090", "vram": 24, "clock_speed": 2.5, "architecture": "Ada Lovelace", "price": 2000},
    {"name": "NVIDIA GeForce RTX 4080", "vram": 16, "clock_speed": 2.2, "architecture": "Ada Lovelace", "price": 1200},
    {"name": "NVIDIA GeForce RTX 3060", "vram": 12, "clock_speed": 1.8, "architecture": "Ampere", "price": 400},
    {"name": "AMD Radeon RX 7900 XTX", "vram": 24, "clock_speed": 2.3, "architecture": "RDNA 3", "price": 1000},
    {"name": "AMD Radeon RX 6700 XT", "vram": 12, "clock_speed": 2.4, "architecture": "RDNA 2", "price": 350},
]

PROCESSORS = [
    {"name": "Intel Core i9-13900K", "clock_speed": 3.0, "cores": 24, "threads": 32, "socket": "LGA1700", "price": 600},
    {"name": "Intel Core i7-13700K", "clock_speed": 3.4, "cores": 16, "threads": 24, "socket": "LGA1700", "price": 400},
    {"name": "Intel Core i5-12400F", "clock_speed": 2.5, "cores": 6, "threads": 12, "socket": "LGA1700", "price": 150},
    {"name": "AMD Ryzen 9 7950X", "clock_speed": 4.5, "cores": 16, "threads": 32, "socket": "AM5", "price": 700},
    {"name": "AMD Ryzen 5 5600X", "clock_speed": 3.7, "cores": 6, "threads": 12, "socket": "AM4", "price": 180},
]

MOTHERBOARDS = [
    {"name": "ASUS ROG Maximus Z790", "socket": "LGA1700", "max_ram_slots": 4, "form_factor": "ATX", "price": 500},
    {"name": "MSI MAG B660M Mortar", "socket": "LGA1700", "max_ram_slots": 4, "form_factor": "Micro-ATX", "price": 180},
    {"name": "Gigabyte X670 AORUS", "socket": "AM5", "max_ram_slots": 4, "form_factor": "ATX", "price": 350},
    {"name": "ASRock B550M Steel Legend", "socket": "AM4", "max_ram_slots": 4, "form_factor": "Micro-ATX",
     "price": 120},
]

RAM_MODULES = [
    {"name": "Kingston Fury Beast 32GB", "clock_speed": 5200, "capacity": 32, "memory_type": "DDR5", "price": 150},
    {"name": "Corsair Vengeance LPX 16GB", "clock_speed": 3200, "capacity": 16, "memory_type": "DDR4", "price": 60},
    {"name": "G.Skill Trident Z5 64GB", "clock_speed": 6000, "capacity": 64, "memory_type": "DDR5", "price": 300},
]

POWER_SUPPLIES = [
    {"name": "Corsair RM850x", "power_watts": 850, "certification": "80 Plus Gold", "price": 140},
    {"name": "Be Quiet! Pure Power 11", "power_watts": 600, "certification": "80 Plus Gold", "price": 90},
    {"name": "Seasonic Prime TX-1000", "power_watts": 1000, "certification": "80 Plus Titanium", "price": 300},
]

COMPUTERS = [
    {"name": "Ultimate Gaming PC", "price": 3500, "description": "Top tier gaming machine"},
    {"name": "Office Workstation", "price": 800, "description": "Reliable office PC"},
    {"name": "Creator Studio PC", "price": 2500, "description": "For video editing and 3D"},
]

def create_product(endpoint, data_list, count=3):
    url = f"{BASE_URL}/{endpoint}/"
    print(f"\n--- Filling {endpoint} ---")

    for _ in range(count):
        item_template = random.choice(data_list)

        item = item_template.copy()
        item["quantity"] = random.randint(1, 50)

        if endpoint == "computers":
            item["motherboard"] = random.choice(MOTHERBOARDS)["name"]
            item["processor"] = random.choice(PROCESSORS)["name"]
            item["video_card"] = random.choice(VIDEO_CARDS)["name"]
            item["ram"] = random.choice(RAM_MODULES)["name"]
            item["power_supply"] = random.choice(POWER_SUPPLIES)["name"]

        try:
            response = requests.post(url, json=item, headers=HEADERS)
            if response.status_code == 201:
                print(f"[OK] Created: {item['name']}")
            else:
                print(f"[FAIL] {response.status_code}: {response.text}")
        except Exception as e:
            print(f"[ERR] Connection error: {e}")

if __name__ == "__main__":
    print("Starting product generation...")

    create_product("video-cards", VIDEO_CARDS, count=5)
    create_product("processors", PROCESSORS, count=5)
    create_product("motherboards", MOTHERBOARDS, count=4)
    create_product("ram", RAM_MODULES, count=4)
    create_product("power-supplies", POWER_SUPPLIES, count=3)
    create_product("computers", COMPUTERS, count=3)

    print("\nDone!")