import streamlit as st
import sqlite3
from datetime import datetime
import os

# ---------------- DATABASE PATH FIX ---------------- #

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(BASE_DIR, "service_desk.db")

conn = sqlite3.connect(db_path, check_same_thread=False)
cursor = conn.cursor()

# ---------------- CREATE TABLES ---------------- #

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    email TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    issue_type TEXT,
    description TEXT,
    priority TEXT,
    status TEXT,
    created_date TEXT
)
""")

conn.commit()

# ---------------- CUSTOM CSS ---------------- #

st.markdown("""
<style>
.stApp {
    background-color: #f4f9ff;
}

h1 {
    color: #0d47a1;
    text-align: center;
}

h2, h3 {
    color: #1b5e20;
}

div.stButton > button {
    background-color: #1565c0;
    color: white;
    border-radius: 8px;
    height: 3em;
    width: 100%;
    font-size: 16px;
}

div.stButton > button:hover {
    background-color: #0d47a1;
    color: white;
}

.ticket-box {
    background-color: white;
    padding: 15px;
    border-radius: 12px;
    box-shadow: 2px 2px 10px rgba(0,0,0,0.1);
    margin-bottom: 15px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- SESSION ---------------- #

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- FUNCTIONS ---------------- #

def login_user(email, password):
    cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    return cursor.fetchone()

def logout():
    st.session_state.logged_in = False
    st.session_state.user = None

# ---------------- MAIN TITLE ---------------- #

st.title("💻 IT Service Desk Management System")

# ======================================================
# ================= NOT LOGGED IN ======================
# ======================================================

if not st.session_state.logged_in:

    menu = st.sidebar.selectbox("Menu", ["Login", "Register"])

    if menu == "Register":
        st.subheader("Create Account")

        name = st.text_input("Full Name")
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        role = st.selectbox("Select Role", ["User", "Admin", "Technician"])

        if st.button("Register"):
            try:
                cursor.execute(
                    "INSERT INTO users (name,email,password,role) VALUES (?,?,?,?)",
                    (name, email, password, role)
                )
                conn.commit()
                st.success("Account Created Successfully! Now Login.")
            except:
                st.error("Email already exists!")

    elif menu == "Login":
        st.subheader("Login")

        email = st.text_input("Email")
        password = st.text_input("Password", type="password")

        if st.button("Login"):
            user = login_user(email, password)

            if user:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.success("Login Successful!")
                st.rerun()
            else:
                st.error("Invalid Email or Password")

# ======================================================
# ================= LOGGED IN ==========================
# ======================================================

else:
    user = st.session_state.user
    role = user[4]

    st.success(f"Welcome {user[1]} ({role})")

    if st.button("Logout"):
        logout()
        st.rerun()

    st.markdown("---")

    status_color = {
        "Open": "red",
        "In Progress": "orange",
        "Resolved": "green",
        "Closed": "blue"
    }

    # ================= USER DASHBOARD ================= #

    if role == "User":

        st.header("🎫 Raise New Ticket")

        issue = st.selectbox("Issue Type", ["Network", "Software", "Hardware"])
        description = st.text_area("Describe the Problem")
        priority = st.selectbox("Priority", ["Low", "Medium", "High"])

        if st.button("Submit Ticket"):
            if description.strip() == "":
                st.warning("Please enter description!")
            else:
                created_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

                cursor.execute("""
                    INSERT INTO tickets 
                    (user_id, issue_type, description, priority, status, created_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (user[0], issue, description, priority, "Open", created_date))

                conn.commit()
                st.success("Ticket Submitted Successfully!")
                st.rerun()

        st.markdown("---")
        st.header("📄 Your Tickets")

        cursor.execute("SELECT * FROM tickets WHERE user_id=?", (user[0],))
        tickets = cursor.fetchall()

        if tickets:
            for t in tickets:
                st.markdown(f"""
                <div class="ticket-box">
                <b>🆔 Ticket ID:</b> {t[0]} <br>
                <b>📌 Issue:</b> {t[2]} <br>
                <b>📝 Description:</b> {t[3]} <br>
                <b>⚡ Priority:</b> {t[4]} <br>
                <b>📅 Created:</b> {t[6]} <br>
                <b>Status:</b> 
                <span style='color:{status_color.get(t[5], "black")}; font-weight:bold'>
                {t[5]}
                </span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No tickets found.")

    # ================= ADMIN DASHBOARD ================= #

    elif role == "Admin":

        st.header("📊 Admin Dashboard")

        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

        if tickets:
            for t in tickets:
                st.markdown(f"""
                <div class="ticket-box">
                <b>🆔 Ticket ID:</b> {t[0]} <br>
                <b>👤 User ID:</b> {t[1]} <br>
                <b>📌 Issue:</b> {t[2]} <br>
                <b>⚡ Priority:</b> {t[4]} <br>
                <b>Status:</b> 
                <span style='color:{status_color.get(t[5], "black")}; font-weight:bold'>
                {t[5]}
                </span>
                </div>
                """, unsafe_allow_html=True)

                new_status = st.selectbox(
                    f"Change Status for Ticket {t[0]}",
                    ["Open", "In Progress", "Resolved", "Closed"],
                    key=f"admin_{t[0]}"
                )

                if st.button(f"Update Ticket {t[0]}", key=f"admin_btn_{t[0]}"):
                    cursor.execute(
                        "UPDATE tickets SET status=? WHERE ticket_id=?",
                        (new_status, t[0])
                    )
                    conn.commit()
                    st.success("Ticket Updated!")
                    st.rerun()
        else:
            st.info("No tickets available.")

    # ================= TECHNICIAN DASHBOARD ================= #

    elif role == "Technician":

        st.header("🛠 Technician Dashboard")

        cursor.execute("SELECT * FROM tickets")
        tickets = cursor.fetchall()

        if tickets:
            for t in tickets:
                st.markdown(f"""
                <div class="ticket-box">
                <b>🆔 Ticket ID:</b> {t[0]} <br>
                <b>📌 Issue:</b> {t[2]} <br>
                <b>⚡ Priority:</b> {t[4]} <br>
                <b>Status:</b> 
                <span style='color:{status_color.get(t[5], "black")}; font-weight:bold'>
                {t[5]}
                </span>
                </div>
                """, unsafe_allow_html=True)

                new_status = st.selectbox(
                    f"Update Status for Ticket {t[0]}",
                    ["In Progress", "Resolved", "Closed"],
                    key=f"tech_{t[0]}"
                )

                if st.button(f"Update Status {t[0]}", key=f"tech_btn_{t[0]}"):
                    cursor.execute(
                        "UPDATE tickets SET status=? WHERE ticket_id=?",
                        (new_status, t[0])
                    )
                    conn.commit()
                    st.success("Status Updated!")
                    st.rerun()
        else:
            st.info("No tickets available.")