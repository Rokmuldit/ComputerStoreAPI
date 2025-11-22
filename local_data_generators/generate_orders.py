import requests
import random
from faker import Faker

# --- КОНФІГУРАЦІЯ ---
BASE_URL = "http://127.0.0.1:8000"
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiQ29tcHV0ZXJTdG9yZUFQSSJ9.d54OA0jbWWzO8_CNiIPRXkQKl2GeGc0jAeuuabexRVY"
HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "Content-Type": "application/json"
}

ORDER_COUNT = 20
CONFIRM_CHANCE = 0.7  # 70% замовлень будуть підтверджені

fake = Faker('uk_UA')


def get_json(endpoint):
    """Отримати список об'єктів (товарів або менеджерів)"""
    try:
        resp = requests.get(f"{BASE_URL}/{endpoint}/", headers=HEADERS)
        if resp.status_code == 200:
            return resp.json()
        print(f"[ERR] Failed to fetch {endpoint}: {resp.status_code}")
        return []
    except Exception as e:
        print(f"[ERR] Connection error: {e}")
        return []


def generate_phone():
    operators = ["067", "068", "096", "050", "066", "095", "063", "093"]
    return f"+38{random.choice(operators)}{fake.numerify('#######')}"


def create_order(products, managers):
    if not products:
        print("No products available to create order.")
        return

    cart_items = []
    selected_products = random.sample(products, k=random.randint(1, min(4, len(products))))

    for prod in selected_products:
        cart_items.append({
            "product_id": prod['id'],
            "quantity": random.randint(1, 3)
        })

    order_data = {
        "first_name": fake.first_name(),
        "last_name": fake.last_name(),
        "patronymic": fake.middle_name(),
        "phone_number": generate_phone(),
        "items": cart_items
    }

    try:
        resp = requests.post(f"{BASE_URL}/orders/", json=order_data, headers=HEADERS)

        if resp.status_code == 201:
            order = resp.json()
            print(f"[OK] Order created: {order['id']} | Sum: {order['total_amount']}")

            if managers and random.random() < CONFIRM_CHANCE:
                confirm_order(order['id'], managers)
        else:
            print(f"[FAIL] Create order: {resp.status_code} - {resp.text}")

    except Exception as e:
        print(f"[ERR] {e}")


def confirm_order(order_id, managers):
    """Призначає менеджера і підтверджує замовлення"""
    manager = random.choice(managers)
    confirm_data = {"manager_id": manager['id']}

    resp = requests.post(f"{BASE_URL}/orders/{order_id}/confirm", json=confirm_data, headers=HEADERS)

    if resp.status_code == 200:
        print(f"   -> Confirmed by {manager['name']} {manager['surname']}")
    else:
        print(f"   -> Confirm failed: {resp.status_code} - {resp.text}")



if __name__ == "__main__":
    print("Fetching resources...")

    all_products = get_json(f"products")

    print(f"Found {len(all_products)} products.")

    all_managers = get_json("managers")
    print(f"Found {len(all_managers)} managers.")

    if not all_products:
        print("CRITICAL: Database is empty. Run generate_products.py first!")
        exit()

    print(f"\nGenerating {ORDER_COUNT} orders...")

    for i in range(ORDER_COUNT):
        create_order(all_products, all_managers)

    print("\nDone.")