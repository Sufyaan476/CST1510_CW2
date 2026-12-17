import streamlit as st
import sqlite3
from pathlib import Path

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

DATA_FOLDER = Path(__file__).parent / "DATA"

def ensure_data(conn):
    """Load DATA/raw.csv into the records table if it is empty or missing."""
    try:
        has_data = count_records(conn) > 0
    except sqlite3.OperationalError:        # the records table does not exist yet
        has_data = False

    if not has_data:
        csv_file = DATA_FOLDER / "raw.csv"
        if csv_file.exists():
            load_csv(conn, csv_file)

st.set_page_config(page_title="CoviTrack App", layout="wide")
init_session()

conn = connect_database()
create_user_table(conn)

st.title("CoviTrack App")

if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard**, **Explore**, **Manage** and **Ask AI**")
    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])
    
    with login_tab:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in")
        if submitted:
            ok, message = login_user(conn, username, password)
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])          # the username and role stored in the database
                st.rerun()
            else:
                st.error(message)

    with register_tab:
        with st.form("register_form"):
            fname = st.text_input("Kindly provide your first name")
            lname = st.text_input("Kindly provide your last name")
            new_name = st.text_input("Choose a username")
            new_password = st.text_input("Choose a password (8+ characters with at least 1 capital letter and 1 special character)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            registered = st.form_submit_button("Register")
        if registered:
            if new_password != confirm:
                st.error("The two passwords do not match.")
            else:
                ok, message = register_user(conn, fname, lname, new_name, new_password)
                if ok:
                    st.success(message)
                else:
                    st.error(message)

conn.close()
