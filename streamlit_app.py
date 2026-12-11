import streamlit as st
import sqlite3
import hashlib
import secrets

st.set_page_config(
    page_title="Smart Campus AI",
    page_icon="🎓",
    layout="wide"
)

# ---------- DATABASE ----------
conn = sqlite3.connect("campus.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")
conn.commit()


def hash_password(password, salt=None):
    if salt is None:
        salt = secrets.token_hex(16)

    hashed = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        100000
    ).hex()

    return salt + ":" + hashed


def verify_password(password, stored):
    salt, old_hash = stored.split(":")
    return hash_password(password, salt).split(":")[1] == old_hash


# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_name" not in st.session_state:
    st.session_state.student_name = ""


# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background-color: #f3f6fc;
}
h1, h2, h3 {
    color: #183153;
}
.stButton button {
    background: #2563eb;
    color: white;
    border-radius: 10px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)


# ---------- LOGIN PAGE ----------
if not st.session_state.logged_in:

    st.title("🎓 Smart Campus AI Assistant")
    st.subheader("Your Digital College Companion")

    page = st.radio(
        "Select Option",
        ["Login", "Register"],
        horizontal=True
    )

    if page == "Register":
        st.header("📝 Student Registration")

        name = st.text_input("Full Name")
        email = st.text_input("Email Address")
        password = st.text_input(
            "Create Password",
            type="password"
        )
        confirm = st.text_input(
            "Confirm Password",
            type="password"
        )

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
                    cursor.execute(
                        "INSERT INTO students(name,email,password) VALUES(?,?,?)",
                        (name.strip(), email.strip().lower(),
                         hash_password(password))
                    )
                    conn.commit()
                    st.success("Account created! Please login.")

                except sqlite3.IntegrityError:
                    st.error("Email already registered.")

    else:
        st.header("🔐 Student Login")

        email = st.text_input("Email Address")
        password = st.text_input(
            "Password",
            type="password"
        )

        if st.button("Login"):
            cursor.execute(
                "SELECT name,password FROM students WHERE email=?",
                (email.strip().lower(),)
            )
            student = cursor.fetchone()

            if student and verify_password(password, student[1]):
                st.session_state.logged_in = True
                st.session_state.student_name = student[0]
                st.rerun()
            else:
                st.error("Invalid email or password.")


# ---------- STUDENT DASHBOARD ----------
else:

    st.sidebar.title("🎓 Smart Campus")
    st.sidebar.write(
        "Welcome, " + st.session_state.student_name
    )

    menu = st.sidebar.radio(
        "Navigation",
        ["Home", "Chatbot", "Notes",
         "Timetable", "Exam Schedule", "Quiz"]
    )

    if st.sidebar.button("Logout"):
        st.session_state.logged_in = False
        st.session_state.student_name = ""
        st.rerun()

    if menu == "Home":
        st.title("Welcome to Smart Campus! 👋")
        st.subheader("Your Digital Campus Dashboard")

        col1, col2 = st.columns(2)

        with col1:
            st.info("📚 Notes Management")
            st.info("📅 Class Timetable")
            st.info("🤖 AI College Chatbot")

        with col2:
            st.info("📝 Online Quiz")
            st.info("📢 Exam Notifications")

        st.success("You are successfully logged in!")

    elif menu == "Chatbot":
        st.title("🤖 College Assistant")
        question = st.text_input("Ask a college question")

        if st.button("Ask"):
            st.info("Chatbot knowledge base will be connected next.")

    elif menu == "Notes":
        st.title("📚 Study Notes")
        st.write("Notes module will be developed next.")

    elif menu == "Timetable":
        st.title("📅 Class Timetable")
        st.write("Timetable module will be developed next.")

    elif menu == "Exam Schedule":
        st.title("📝 Exam Schedule")
        st.write("Exam schedule module will be developed next.")

    elif menu == "Quiz":
        st.title("🎯 Online Quiz")
        st.write("Quiz module will be developed next.")
