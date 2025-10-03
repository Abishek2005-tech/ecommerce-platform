import bcrypt

# --- Enter the new password for your new admin ---
new_password = "superpass123"

# --- This part creates the hash ---
password_bytes = new_password.encode('utf-8')
hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())
hashed_password_string = hashed_password.decode('utf-8')

# --- This prints the final hash string ---
print("--- COPY THE ENTIRE HASH BELOW ---")
print(hashed_password_string)
print("---------------------------------")