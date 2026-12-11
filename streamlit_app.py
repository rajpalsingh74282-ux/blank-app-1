import streamlit as st
import sqlite3
import hashlib

st.set_page_config(page_title="Smart Campus", page_icon="🎓")

# --- Database ---
conn = sqlite3.connect("campus.db", check_same_thread=False)
cursor = conn.cursor()
cursor.execute("""CREATE TABLE IF NOT EXISTS students (
    name TEXT, email TEXT PRIMARY KEY, password TEXT
)""")
conn.commit()

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def verify_password(p, h):
    return hashlib.sha256(p.encode()).hexdigest() == h

# --- Session ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "is_admin" not in st.session_state:
    st.session_state.is_admin = False

# --- LOGIN / REGISTER ---
if not st.session_state.logged_in:
    st.title("🎓 Smart Campus")
    st.subheader("Your Digital Campus Companion")
    page = st.radio("Select Option", ["Login", "Register", "Admin Login"], horizontal=True)

    if page == "Register":
        st.header("📝 Student Registration")
        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input("Create Password", type="password")
        confirm = st.text_input("Confirm Password", type="password")
        if st.button("Create Account"):
            if not name.strip() or not email.strip() or not password:
                st.error("Please fill all fields.")
            elif "@" not in email or "." not in email:
                st.error("Enter a valid email.")
            elif len(password) < 6:
                st.error("Password must be at least 6 characters.")
            elif password != confirm:
                st.error("Passwords do not match.")
            else:
                try:
                    cursor.execute("INSERT INTO students(name,email,password) VALUES(?,?,?)", (name.strip(), email.strip().lower(), hash_password(password)))
                    conn.commit()
                    st.success("Account created! Please login.")
                except sqlite3.IntegrityError:
                    st.error("Email already registered.")

    elif page == "Login":
        st.header("🔐 Student Login")
        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")
        if st.button("Login"):
            cursor.execute("SELECT name,password FROM students WHERE email=?", (email.strip().lower(),))
            student = cursor.fetchone()
            if student and verify_password(password, student[1]):
                st.session_state.logged_in = True
                st.session_state.student_name = student[0]
                st.session_state.is_admin = False
                st.rerun()
            else:
                st.error("Invalid email or password.")

    elif page == "Admin Login":
        st.header("🔐 Admin Login")
        admin_email = st.text_input("Admin Email")
        admin_password = st.text_input("Admin Password", type="password")
        if st.button("Admin Login"):
            saved_email = st.secrets.get("ADMIN_EMAIL", "")
            saved_password = st.secrets.get("ADMIN_PASSWORD", "")
            if admin_email == saved_email and admin_password == saved_password and saved_email and saved_password:
                st.session_state.logged_in = True
                st.session_state.student_name = "Admin"
                st.session_state.is_admin = True
                st.success("Admin Login Successful!")
                st.rerun()
            else:
                st.error("Invalid Admin Email or Password.")

# --- DASHBOARD ---
else:
    st.sidebar.title("🎓 Smart Campus")
    st.sidebar.write("Welcome, " + st.session_state.student_name)
    menu = st.sidebar.radio("Menu", ["Dashboard", "My Courses", "Attendance", "Logout"])

    if menu == "Logout":
        st.session_state.logged_in = False
        st.session_state.student_name = ""
        st.session_state.is_admin = False
        st.rerun()
    elif menu == "Dashboard":
        st.title("Welcome, " + st.session_state.student_name)
        if st.session_state.is_admin:
            st.success("You are logged in as ADMIN 👨‍💼")
            st.write("Admin Panel - Yahan tum students dekh sakte ho.")
            cursor.execute("SELECT name, email FROM students")
            rows = cursor.fetchall()
            st.write(f"Total Students: {len(rows)}")
            for r in rows:
                st.write(f"- {r[0]} ({r[1]})")
        else:
            st.write("Welcome to your Student Dashboard!")
    elif menu == "My Courses":
        st.title("My Courses")
        st.write("Courses yahan dikhenge.")
    elif menu == "Attendance":
        st.title("Attendance")
        st.write("Attendance yahan dikhegi.")
