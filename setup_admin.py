import json
import os
from getpass import getpass
from werkzeug.security import generate_password_hash

USERS_FILE = "data/users.json"


def load_users():
    if not os.path.exists(USERS_FILE):
        return []

    with open(USERS_FILE, "r") as file:
        try:
            return json.load(file)
        except json.JSONDecodeError:
            return []


def save_users(users):
    with open(USERS_FILE, "w") as file:
        json.dump(users, file, indent=4)


print("\n=== AI Resume Screening System ===")
print("       ADMIN ACCOUNT SETUP")
print("-----------------------------------")

email = input("Enter admin email: ").strip().lower()
password = getpass("Enter admin password: ")
confirm_password = getpass("Confirm admin password: ")

if password != confirm_password:
    print("Passwords do not match.")
    exit()

if len(password) < 8:
    print("Password must contain at least 8 characters.")
    exit()

users = load_users()

for user in users:
    if user["email"] == email:
        print("An account with this email already exists.")
        exit()

admin = {
    "id": len(users) + 1,
    "name": "System Administrator",
    "email": email,
    "password": generate_password_hash(password),
    "role": "admin"
}

users.append(admin)
save_users(users)

print("\nAdmin account created successfully!")
print("You can now use these credentials on the login page.")