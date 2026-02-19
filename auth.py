import json
import bcrypt
import os

# -------------------------------------------
# Load / Save Users
# -------------------------------------------
def load_users():
    if not os.path.exists("users.json"):
        return {}

    try:
        with open("users.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_users(users):
    with open("users.json", "w") as f:
        json.dump(users, f, indent=4)


# -------------------------------------------
# Password hashing / verification
# -------------------------------------------
def hash_password(password):
    """
    Generates a secure hash using bcrypt.
    """
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt())


def check_password(password, hashed):
    """
    Verifies if a password matches its hashed version.
    """
    return bcrypt.checkpw(password.encode(), hashed)


# -------------------------------------------
# Create account
# -------------------------------------------
def create_account():
    users = load_users()

    print("\n--- Create Account ---")
    username = input("Choose a username: ")

    if username in users:
        print("❌ Username already exists. Try another.\n")
        return

    password = input("Choose a password: ")

    hashed = hash_password(password)

    # bcrypt hashes are bytes → convert to string for JSON storage
    users[username] = hashed.decode()  

    save_users(users)
    print("✅ Account created successfully!\n")


# -------------------------------------------
# Login
# -------------------------------------------
def login():
    users = load_users()

    print("\n--- Login ---")
    username = input("Username: ")

    if username not in users:
        print("❌ User not found!\n")
        return

    password = input("Password: ")
    stored_hash = users[username].encode()   # convert stored hash back to bytes

    if check_password(password, stored_hash):
        print("✅ Login successful! Welcome", username, "\n")
    else:
        print("❌ Incorrect password!\n")


# -------------------------------------------
# Main Menu
# -------------------------------------------
def main():
    while True:
        print("==== Authentication System ====")
        print("1. Create account")
        print("2. Login")
        print("3. Exit")

        choice = input("Choose an option: ")

        if choice == "1":
            create_account()
        elif choice == "2":
            login()
        elif choice == "3":
            print("Goodbye!")
            break
        else:
            print("❌ Invalid choice\n")


# -------------------------------------------
# Start program
# -------------------------------------------
if __name__ == "__main__":
    main()
