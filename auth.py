import pandas as pd
import os

USER_FILE = "data/users.xlsx"

def init_user_db():
    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(USER_FILE):
        df = pd.DataFrame(columns=["Name", "Email", "Phone", "Gender", "Password"])
        df.to_excel(USER_FILE, index=False)

def register_user(name, email, phone, gender, password):
    init_user_db()
    df = pd.read_excel(USER_FILE)

    if email in df["Email"].values:
        return "User already exists"

    new_user = pd.DataFrame([[name, email, phone, gender, password]],
                            columns=df.columns)

    df = pd.concat([df, new_user], ignore_index=True)
    df.to_excel(USER_FILE, index=False)

    return "Registered Successfully"

def login_user(email, password):
    init_user_db()
    df = pd.read_excel(USER_FILE)

    # Clean data (IMPORTANT)
    df["Email"] = df["Email"].astype(str).str.strip().str.lower()
    df["Password"] = df["Password"].astype(str).str.strip()

    email = email.strip().lower()
    password = password.strip()

    user = df[(df["Email"] == email) & (df["Password"] == password)]

    print("DEBUG USERS:\n", df)   # <-- remove later
    print("INPUT:", email, password)

    return not user.empty