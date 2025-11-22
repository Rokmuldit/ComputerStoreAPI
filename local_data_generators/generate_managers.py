import requests
import random
from faker import Faker

API_URL = "http://127.0.0.1:8000/managers/"
COUNT = 10
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJuYW1lIjoiQ29tcHV0ZXJTdG9yZUFQSSJ9.d54OA0jbWWzO8_CNiIPRXkQKl2GeGc0jAeuuabexRVY"

fake = Faker('uk_UA')

ROLES = [10, 20, 30]

def generate_phone():
    operators = ["067", "068", "096", "097", "098", "050", "066", "095", "099", "063", "093", "073"]
    operator = random.choice(operators)
    number = fake.numerify("#######")
    return f"+38{operator}{number}"

def create_manager():
    data = {
        "name": fake.first_name(),
        "surname": fake.last_name(),
        "patronymic": fake.middle_name(),
        "phone_number": generate_phone(),
        "date_of_birth": fake.date_of_birth(minimum_age=20, maximum_age=50).strftime("%Y-%m-%d"),
        "role": random.choice(ROLES)
    }

    headers = {
        "Authorization": f"Bearer {TOKEN}",
        "Content-Type": "application/json"
    }

    try:
        response = requests.post(API_URL, json=data, headers=headers)
        if response.status_code == 201:
            print(f"[SUCCESS] Created: {data['name']} {data['surname']} ({data['role']})")
        else:
            print(f"[ERROR] {response.status_code}: {response.text}")
    except Exception as e:
        print(f"[EXCEPTION] {e}")

if __name__ == "__main__":
    print(f"Starting generation of {COUNT} managers...")
    for _ in range(COUNT):
        create_manager()
    print("Done.")