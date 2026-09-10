import streamlit as st
import requests


url = st.secrets["SUPABASE_URL"]
key = st.secrets["SUPABASE_KEY"]

response = requests.get(
    f"{url}/auth/v1/settings",
    headers={
        "apikey": key
    },
    timeout=10
)

print("Status:", response.status_code)

if response.ok:
    print("Supabase Auth connection: SUCCESS")
else:
    print("Supabase Auth connection: FAILED")
    print(response.text)