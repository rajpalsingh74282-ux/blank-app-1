import streamlit as st
import sqlite3
import hashlib
import datetime

st.set_page_config(page_title="Student Management", page_icon="🎓")

# ---------- DATABASE ----------
conn = sqlite3.connect("school.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS app_users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT,
    email TEXT UNIQUE,
    password_hash TEXT,
    role TEXT
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    subject TEXT,
    content TEXT
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT,
    subject TEXT,
    time TEXT
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    exam_date TEXT
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    score INTEGER,
    total INTEGER
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    attendance_date TEXT NOT NULL,
    status TEXT NOT NULL
)
""")
conn.commit()

cursor.execute("""
CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    course_name TEXT,
    teacher TEXT
)
""")
conn.commit()

def hash_password(p):
    return hashlib.sha256(p.encode()).hexdigest()

def seed_data():
    cursor.execute("SELECT * FROM app_users WHERE email = ?", ("admin@campus.com",))
    admin = cursor.fetchone()
    if not admin:
        cursor.execute("""
            INSERT INTO app_users (full_name, email, password_hash, role)
            VALUES (?, ?, ?, 'Admin')
        """, ("Campus Admin", "admin@campus.com", hash_password("Admin@123")))
        conn.commit()

seed_data()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = ""
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "student_email" not in st.session_state:
    st.session_state.student_email = ""

# ---------- LOGIN / SIGNUP ----------
if not st.session_state.logged_in:
    st.title("🎓 Student Management System")
    tab1, tab2, tab3 = st.tabs(["Student Login", "Student Signup", "Admin Login"])
    with tab1:
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_pass")
        if st.button("Login as Student"):
            cursor.execute("SELECT full_name, password_hash, role FROM app_users WHERE email = ?", (email.strip().lower(),))
            row = cursor.fetchone()
            if row and row[1] == hash_password(password) and row[2] == "Student":
                st.session_state.logged_in = True
                st.session_state.role = "student"
                st.session_state.student_name = row[0]
                st.session_state.student_email = email.strip().lower()
                st.rerun()
            else:
                st.error("Wrong email or password")
    with tab2:
        name = st.text_input("Full Name", key="signup_name")
        email2 = st.text_input("Email", key="signup_email")
        password2 = st.text_input("Password", type="password", key="signup_pass")
        if st.button("Create Account"):
            if name.strip() and email2.strip() and password2:
                try:
                    cursor.execute(
                        "INSERT INTO app_users (full_name, email, password_hash, role) VALUES (?, ?, ?, 'Student')",
                        (name.strip(), email2.strip().lower(), hash_password(password2))
                    )
                    conn.commit()
                    st.success("Account created! Now login.")
                except:
                    st.error("This email already exists!")
            else:
                st.warning("Please fill all fields")
    with tab3:
        a_email = st.text_input("Admin Email", key="admin_email")
        a_pass = st.text_input("Admin Password", type="password", key="admin_pass")
        if st.button("Login as Admin"):
            cursor.execute("SELECT full_name, password_hash, role FROM app_users WHERE email = ?", (a_email.strip().lower(),))
            row = cursor.fetchone()
            if row and row[1] == hash_password(a_pass) and row[2] == "Admin":
                st.session_state.logged_in = True
                st.session_state.role = "admin"
                st.session_state.student_name = row[0]
                st.session_state.student_email = a_email.strip().lower()
                st.rerun()
            else:
                st.error("Wrong admin login")
    st.stop()

# ---------- SIDEBAR ----------
st.sidebar.title(f"Welcome, {st.session_state.student_name}")
if st.session_state.role == "admin":
    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Study Notes", "My Timetable", "Exam Schedule", "Attendance", "Quiz Results", "My Courses"])
else:
    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Study Notes", "My Timetable", "Exam Schedule", "Attendance", "My Courses"])

if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.role = ""
    st.session_state.student_name = ""
    st.session_state.student_email = ""
    st.rerun()

# ---------- DASHBOARD ----------
if menu == "Dashboard":
    st.title("📊 Dashboard")
    st.write(f"Hello, {st.session_state.student_name}!")
    st.write(f"Role: {st.session_state.role}")
    cursor.execute("SELECT COUNT(*) FROM app_users WHERE role = 'Student'")
    st.metric("Total Students", cursor.fetchone()[0])
    cursor.execute("SELECT COUNT(*) FROM notes")
    st.metric("Total Notes", cursor.fetchone()[0])
    cursor.execute("SELECT COUNT(*) FROM attendance")
    st.metric("Total Attendance Records", cursor.fetchone()[0])

elif menu == "Study Notes":
    st.title("📚 Study Notes")
    if st.session_state.role == "admin":
        st.subheader("Add New Note")
        t = st.text_input("Title")
        s = st.text_input("Subject")
        c = st.text_area("Content")
        if st.button("Save Note"):
            if t.strip() and s.strip():
                cursor.execute("INSERT INTO notes (title, subject, content) VALUES (?, ?, ?)", (t.strip(), s.strip(), c))
                conn.commit()
                st.success("Note Saved!")
                st.rerun()
    st.divider()
    cursor.execute("SELECT title, subject, content FROM notes ORDER BY id DESC")
    rows = cursor.fetchall()
    if rows:
        for r in rows:
            st.subheader(r[0])
            st.write(f"Subject: {r[1]}")
            st.write(r[2])
            st.divider()
    else:
        st.info("No notes found.")

elif menu == "My Timetable":
    st.title("🗓️ My Timetable")
    if st.session_state.role == "admin":
        st.subheader("Add Timetable")
        d = st.selectbox("Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"])
        sub = st.text_input("Subject")
        tm = st.text_input("Time - e.g. 10:00 AM")
        if st.button("Save Timetable"):
            if sub.strip():
                cursor.execute("INSERT INTO timetable (day, subject, time) VALUES (?, ?, ?)", (d, sub.strip(), tm))
                conn.commit()
                st.success("Saved!")
                st.rerun()
    st.divider()
    cursor.execute("SELECT day, subject, time FROM timetable ORDER BY id DESC")
    rows = cursor.fetchall()
    if rows:
        st.dataframe([{"Day": r[0], "Subject": r[1], "Time": r[2]} for r in rows], use_container_width=True)
    else:
        st.info("No timetable found.")

elif menu == "Exam Schedule":
    st.title("📝 Exam Schedule")
    if st.session_state.role == "admin":
        st.subheader("Add Exam")
        esub = st.text_input("Exam Subject")
        edate = st.date_input("Exam Date")
        if st.button("Save Exam"):
            if esub.strip():
                cursor.execute("INSERT INTO exams (subject, exam_date) VALUES (?, ?)", (esub.strip(), str(edate)))
                conn.commit()
                st.success("Exam Saved!")
                st.rerun()
    st.divider()
    cursor.execute("SELECT subject, exam_date FROM exams ORDER BY id DESC")
    rows = cursor.fetchall()
    if rows:
        st.dataframe([{"Subject": r[0], "Date": r[1]} for r in rows], use_container_width=True)
    else:
        st.info("No exams found.")

elif menu == "Attendance":
    st.title("📅 Student Attendance")
    st.write("Mark and manage student attendance.")
    if st.session_state.role == "admin":
        st.subheader("📝 Mark Attendance")
        student_name = st.text_input("Enter Student Name")
        attendance_date = st.date_input("Select Date")
        status = st.selectbox("Attendance Status", ["Present", "Absent"])
        if st.button("Save Attendance"):
            if student_name.strip():
                cursor.execute(
                    "INSERT INTO attendance (student_name, attendance_date, status) VALUES (?, ?, ?)",
                    (student_name.strip(), str(attendance_date), status)
                )
                conn.commit()
                st.success("Attendance Saved Successfully! 🎉")
            else:
                st.warning("Please enter student name.")
    st.divider()
    st.subheader("📊 Attendance Records")
    if st.session_state.role == "admin":
        cursor.execute("SELECT student_name, attendance_date, status FROM attendance ORDER BY id DESC")
    else:
        cursor.execute("SELECT student_name, attendance_date, status FROM attendance WHERE student_name = ? ORDER BY id DESC", (st.session_state.student_name,))
    records = cursor.fetchall()
    if records:
        st.dataframe([{"Student": r[0], "Date": r[1], "Status": r[2]} for r in records], use_container_width=True)
    else:
        st.info("No attendance records found.")

elif menu == "Quiz Results":
    st.title("📊 Quiz Results")
    cursor.execute("SELECT student_name, score, total FROM quiz_results ORDER BY id DESC")
    results = cursor.fetchall()
    if results:
        st.dataframe([{"Student": r[0], "Score": r[1], "Total Marks": r[2]} for r in results], use_container_width=True)
    else:
        st.info("No quiz results saved yet.")

elif menu == "My Courses":
    st.title("📖 My Courses")
    if st.session_state.role == "admin":
        st.subheader("Add Course")
        cn = st.text_input("Course Name")
        tc = st.text_input("Teacher Name")
        if st.button("Save Course"):
            if cn.strip():
                cursor.execute("INSERT INTO courses (course_name, teacher) VALUES (?, ?)", (cn.strip(), tc))
                conn.commit()
                st.success("Course Saved!")
                st.rerun()
    st.divider()
    cursor.execute("SELECT course_name, teacher FROM courses ORDER BY id DESC")
    rows = cursor.fetchall()
    if rows:
        st.dataframe([{"Course": r[0], "Teacher": r[1]} for r in rows], use_container_width=True)
    else:
        st.info("No courses yet. Default: Maths, Science, English, Computer")
