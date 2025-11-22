import secrets

def generate_secret_key(length):
    return secrets.token_urlsafe(length)

if __name__ == "__main__":
    print(generate_secret_key(32))