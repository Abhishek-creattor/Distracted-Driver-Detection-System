import pandas as pd
import os
from datetime import datetime

LOG_FILE = "data/logs.xlsx"

def init_log_db():
    if not os.path.exists("data"):
        os.makedirs("data")

    if not os.path.exists(LOG_FILE):
        df = pd.DataFrame(columns=["Email", "Event", "Time"])
        df.to_excel(LOG_FILE, index=False)

def log_event(email, event):
    init_log_db()
    df = pd.read_excel(LOG_FILE)

    new = pd.DataFrame([[
        email,
        event,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ]], columns=df.columns)

    df = pd.concat([df, new], ignore_index=True)
    df.to_excel(LOG_FILE, index=False)