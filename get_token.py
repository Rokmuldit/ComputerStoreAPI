from app.auth import create_access_token

def get_token():
    return create_access_token({"name": "ComputerStoreAPI"})

if __name__ == "__main__":
    print(get_token())



