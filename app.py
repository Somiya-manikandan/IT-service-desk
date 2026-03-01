import streamlit as st
import sqlite3
from datetime import datetime

# ---------------- DATABASE ---------------- #

conn = sqlite3.connect("service_desk.db", check_same_thread=False)
cursor = conn.cursor()

# Create users table
cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

# Create tickets table
cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    issue_type TEXT,
    description TEXT,
    priority TEXT,
    status TEXT,
    created_at TEXT
)
""")

conn.commit()

# ---------------- SESSION ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user_role" not in st.session_state:
    st.session_state.user_role = ""
if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "user_name" not in st.session_state:
    st.session_state.user_name = ""

# ---------------- FUNCTIONS ---------------- #

def login_user(email, password):
    cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    return cursor.fetchone()

def register_user(name, email, password, role):
    try:
        cursor.execute("INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
                       (name, email, password, role))
        conn.commit()
        return True
    except:
        return False

# ---------------- LOGIN / REGISTER PAGE ---------------- #

if not st.session_state.logged_in:

    st.title("IT Service Desk Management System")

    menu = st.radio("Select Option", ["Login", "Register"])

    if menu == "Login":
        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(email, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.user_role = user[4]
                st.session_state.user_id = user[0]
                st.session_state.user_name = user[1]
                st.success("Login Successful")
                st.rerun()
            else:
                st.error("Invalid Credentials")

    elif menu == "Register":
        st.subheader("Register")

        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        role = st.selectbox("Select Role", ["User", "Technician", "Admin"])

        if st.button("Register"):
            success = register_user(name, email, password, role)

            if success:
                st.success("Registration Successful. Please Login.")
            else:
                st.error("Email already exists.")

# ---------------- DASHBOARD ---------------- #

else:

    st.title("Dashboard")
    st.write("Welcome,", st.session_state.user_name)
    st.write("Role:", st.session_state.user_role)

    # Logout Button
    if st.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.user_role = ""
        st.session_state.user_id = None
        st.session_state.user_name = ""
        st.rerun()

    # ---------------- USER PANEL ---------------- #

    if st.session_state.user_role == "User":

        st.subheader("Raise Ticket")

        issue_type = st.selectbox("Issue Type", ["Network", "Hardware", "Software", "Other"])
        description = st.text_area("Description")
        priority = st.selectbox("Priority", ["Low", "Medium", "High"])

        if st.button("Submit Ticket"):
            cursor.execute("""
                INSERT INTO tickets (user_id, issue_type, description, priority, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                st.session_state.user_id,
                issue_type,
                description,
                priority,
                "Open",
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
            st.success("Ticket Raised Successfully")

        st.subheader("Your Tickets")

        cursor.execute("SELECT * FROM tickets WHERE user_id=?", (st.session_state.user_id,))
        tickets = cursor.fetchall()

        for t in tickets:
            st.write("Ticket ID:", t[0])
            st.write("Issue:", t[2])
            st.write("Description:", t[3])
            st.write("Priority:", t[4])
            st.write("Status:", t[5])
            st.write("Created At:", t[6])
            st.write("---------------------------")

    # ---------------- TECHNICIAN PANEL ---------------- #

    elif st.session_state.user_role == "Technician":

        st.subheader("All Tickets")

        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

        for t in tickets:
            st.write("Ticket ID:", t[0])
            st.write("Issue:", t[2])
            st.write("Description:", t[3])
            st.write("Priority:", t[4])
            st.write("Current Status:", t[5])

            new_status = st.selectbox(
                f"Update Status for Ticket {t[0]}",
                ["Open", "In Progress", "Resolved", "Closed"],
                key=f"status_{t[0]}"
            )

            if st.button(f"Update {t[0]}"):
                cursor.execute("UPDATE tickets SET status=? WHERE id=?", (new_status, t[0]))
                conn.commit()
                st.success("Status Updated")
                st.rerun()

            st.write("---------------------------")

    # ---------------- ADMIN PANEL ---------------- #

    elif st.session_state.user_role == "Admin":

        st.subheader("All Users")

        cursor.execute("SELECT id, name, email, role FROM users")
        users = cursor.fetchall()

        for u in users:
            st.write("User ID:", u[0])
            st.write("Name:", u[1])
            st.write("Email:", u[2])
            st.write("Role:", u[3])
            st.write("---------------------------")

        st.subheader("All Tickets")

        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

        for t in tickets:
            st.write("Ticket ID:", t[0])
            st.write("User ID:", t[1])
            st.write("Issue:", t[2])
            st.write("Description:", t[3])
            st.write("Priority:", t[4])
            st.write("Status:", t[5])
            st.write("Created At:", t[6])
            st.write("---------------------------")
