import re
import secrets
import hashlib
import sqlite3

connection = sqlite3.connect("studentBody.db")
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS registeredUsers (
    AccountID INTEGER PRIMARY KEY AUTOINCREMENT,
    LastName VARCHAR(255) NOT NULL,
    FirstName VARCHAR(255) NOT NULL,
    Email VARCHAR(255) NOT NULL UNIQUE,
    PasswordHash VARCHAR(255) NOT NULL,
    Verification BOOLEAN DEFAULT 0
)
""")

connection.commit()

# password validation

def valid_password(password, first_name, last_name, email):

    if len(password) < 16:
        print("Password must be at least 16 characters.")
        return False

    if not re.search(r"[A-Z]", password):
        print("Password must contain an uppercase letter.")
        return False

    if not re.search(r"[a-z]", password):
        print("Password must contain an uppercase letter.")
        return False

    if not re.search(r"[0-9]", password):
            print("Password must contain a number.")
            return False

    if not re.search(r"[A-Za-z0-9]", password):
            print("Password must contain a symbol.")
            return False
    
    password_lower = password.lower()

    #Check personal info
    if first_name.lower() in password_lower:
         print("Password cannot contain your first name.")
         return False

    if last_name.lower() in password.lower():
         print("Password cannot contain your last name.")
         return False

    email_parts = email.lower().split("@")

    if email_parts[0] in password_lower:
         print("Password cannot contain info from your email.")

    if email.lower() in password_lower:
         print("Password cannot contain your email address.")
         return False

    return True


    def valid_email(email):

         pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

         return re.match(pattern, email) is not None

    def hash_password(password):

         return hashlib.sha256(password.encode()).hexdigest()

    def create_account():

         print("=== Create an Account ===")

         first_name = input("Enter your First Name: ").strip()
         last_name = input("Enter your Last Name: ").strip()

    while True:
         email = input("Enter Email Address: ").strip()

         if valid_email(email):
              break

         print("Please enter a valid email address.")

    while True:

         password = input("Create a password: ")

         if valid_password(password, first_name, last_name, email):
              break

         print("Please create a password that meets all requirements.")

    while True:

         confirm_password = input("Confirm Password: ")

         if password == confirm_password:
              break

         print("Passwords do not match. Try again.")

    while True:

         agreement = input(
              "Do you agree to the Terms of Service and Privacy Policy? (yes/no): "
         ).lower()

         if agreement == "yes":
              break
         if agreement == "no":
              print("YOu must agree to create an account.")
              return

    print("Please enter yes or no.")

    #Check if email already exist
    cursor.execute(
         "SELECT Email FROM registeredUsers WHERE Email = ?", (email,)
    )

    if cursor.fetchone() is not None:
         print("An account with this email already exists.")
         return

    #Generate verification code
    verification_code = str(secrets.randBelow(90000) + 100000)

    password_hash = hash_password(password)

    #Create account
    cursor.execute("""INSERT INTO registeredUsers
    (LastName, FirstName, Email, PasswordHash, Verification)
    VALUES (?, ?, ?, ?, ?)
    """, (
         last_name,
         first_name,
         email,
         password_hash,
         False
    ))

    account_id = cursor.lastrowid

    connection.commit()

    print("\nAccount created successfully.")
    print("Account ID:", account_id)
    
