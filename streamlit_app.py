import streamlit as st
import sqlite3
import hashlib
from datetime import date, datetime

# ==========================================
# SMART CAMPUS AI ASSISTANT
# ==========================================

st.set_page_config(
    page_title="Smart Campus AI Assistant",
    page_icon="🎓",
    layout="wide"
)

DB_NAME = "smart_campus.db"

# ==========================================
# DATABASE
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

conn = get_connection()
cursor = conn.cursor()

def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()

def create_tables():
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS app_users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'Student'
        );
        CREATE TABLE IF NOT EXISTS campus_notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            subject TEXT,
            content TEXT NOT NULL,
            created_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS campus_timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            day TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            subject TEXT NOT NULL,
            room TEXT
        );
        CREATE TABLE IF NOT EXISTS exam_schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            subject TEXT NOT NULL,
            exam_date TEXT NOT NULL,
            exam_time TEXT,
            room TEXT
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            student_name TEXT NOT NULL,
            attendance_date TEXT NOT NULL,
            status TEXT NOT NULL,
            UNIQUE(student_email, attendance_date)
        );
        CREATE TABLE IF NOT EXISTS quiz_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            option_a TEXT NOT NULL,
            option_b TEXT NOT NULL,
            option_c TEXT NOT NULL,
            option_d TEXT NOT NULL,
            correct_answer TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            student_name TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            attempted_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS chatbot_faq (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            answer TEXT NOT NULL
        );
    """)
    conn.commit()

create_tables()

# ==========================================
# DEFAULT ADMIN AND SAMPLE DATA
# ==========================================

def seed_data():
    cursor.execute("""
        INSERT INTO app_users
        (full_name, email, password_hash, role)
        VALUES (?, ?, ?, 'Admin')
        ON CONFLICT(email) DO UPDATE SET role = 'Admin'
    """, ("Campus Admin", "admin@campus.com", hash_password("Admin@123")))
    count = cursor.execute("SELECT COUNT(*) FROM quiz_questions").fetchone()[0]
    if count == 0:
        questions = [
            ("Which language is used in this project?", "Java", "Python", "C++", "PHP", "B"),
            ("Which database is used in this project?", "Oracle", "MongoDB", "SQLite", "Redis", "C"),
            ("What does DBMS stand for?", "Database Management System", "Data Backup Management Software", "Digital Base Management System", "Database Machine System", "A")
        ]
        cursor.executemany("INSERT INTO quiz_questions (question, option_a, option_b, option_c, option_d, correct_answer) VALUES (?, ?, ?, ?, ?, ?)", questions)
    faq_count = cursor.execute("SELECT COUNT(*) FROM chatbot_faq").fetchone()[0]
    if faq_count == 0:
        faqs = [
            ("Exam kab hai?", "Exam Schedule page pe jake dekho, wahan saare exams ki date hai."),
            ("Attendance kaise dekhu?", "Attendance page pe apni attendance dekh sakte ho."),
            ("Notes kahan milenge?", "Study Notes page pe saare notes milenge."),
            ("Quiz kaise du?", "Quiz page pe jake quiz do, result turant save ho jayega.")
        ]
        cursor.executemany("INSERT INTO chatbot_faq (question, answer) VALUES (?, ?)", faqs)
    conn.commit()

seed_data()

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "role" not in st.session_state:
    st.session_state.role = ""
if "user_name" not in st.session_state:
    st.session_state.user_name = ""
if "user_email" not in st.session_state:
    st.session_state.user_email = ""

# ---------- LOGIN ----------
if not st.session_state.logged_in:
    st.title("🎓 Smart Campus AI Assistant")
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
                st.session_state.user_name = row[0]
                st.session_state.user_email = email.strip().lower()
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
                    cursor.execute("INSERT INTO app_users (full_name, email, password_hash, role) VALUES (?, ?, ?, 'Student')", (name.strip(), email2.strip().lower(), hash_password(password2)))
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
                st.session_state.user_name = row[0]
                st.session_state.user_email = a_email.strip().lower()
                st.rerun()
            else:
                st.error("Wrong admin login")
    st.stop()

# ---------- SIDEBAR ----------
st.sidebar.title(f"Welcome, {st.session_state.user_name}")
if st.session_state.role == "admin":
    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Study Notes", "My Timetable", "Exam Schedule", "Attendance", "Quiz", "Quiz Results", "AI Chatbot"])
else:
    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Study Notes", "My Timetable", "Exam Schedule", "Attendance", "Quiz", "Quiz Results", "AI Chatbot"])
if st.sidebar.button("Logout"):
    st.session_state.logged_in = False
    st.session_state.role = ""
    st.session_state.user_name = ""
    st.session_state.user_email = ""
    st.rerun()

# ---------- DASHBOARD ----------
if menu == "Dashboard":
    st.title("📊 Dashboard")
    st.write(f"Hello, {st.session_state.user_name}! Role: {st.session_state.role}")
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Students", cursor.execute("SELECT COUNT(*) FROM app_users WHERE role='Student'").fetchone()[0])
    c2.metric("Total Notes", cursor.execute("SELECT COUNT(*) FROM campus_notes").fetchone()[0])
    c3.metric("Total Attendance", cursor.execute("SELECT COUNT(*) FROM attendance").fetchone()[0])

elif menu == "Study Notes":
    st.title("📚 Study Notes")
    if st.session_state.role == "admin":
        t = st.text_input("Title")
        s = st.text_input("Subject")
        c = st.text_area("Content")
        if st.button("Save Note"):
            if t.strip():
                cursor.execute("INSERT INTO campus_notes (title, subject, content, created_at) VALUES (?, ?, ?, ?)", (t.strip(), s, c, str(datetime.now())))
                conn.commit()
                st.success("Note Saved!")
                st.rerun()
    st.divider()
    rows = cursor.execute("SELECT title, subject, content FROM campus_notes ORDER BY id DESC").fetchall()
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
        d = st.selectbox("Day", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"])
        st_time = st.text_input("Start Time - e.g. 10:00")
        en_time = st.text_input("End Time - e.g. 11:00")
        sub = st.text_input("Subject")
        room = st.text_input("Room")
        if st.button("Save Timetable"):
            if sub.strip():
                cursor.execute("INSERT INTO campus_timetable (day, start_time, end_time, subject, room) VALUES (?, ?, ?, ?, ?)", (d, st_time, en_time, sub.strip(), room))
                conn.commit()
                st.success("Saved!")
                st.rerun()
    st.divider()
    rows = cursor.execute("SELECT day, start_time, end_time, subject, room FROM campus_timetable ORDER BY id DESC").fetchall()
    if rows:
        st.dataframe([{"Day": r[0], "Start": r[1], "End": r[2], "Subject": r[3], "Room": r[4]} for r in rows], use_container_width=True)
    else:
        st.info("No timetable found.")

elif menu == "Exam Schedule":
    st.title("📝 Exam Schedule")
    if st.session_state.role == "admin":
        esub = st.text_input("Exam Subject")
        edate = st.date_input("Exam Date")
        etime = st.text_input("Exam Time")
        eroom = st.text_input("Room")
        if st.button("Save Exam"):
            if esub.strip():
                cursor.execute("INSERT INTO exam_schedule (subject, exam_date, exam_time, room) VALUES (?, ?, ?, ?)", (esub.strip(), str(edate), etime, eroom))
                conn.commit()
                st.success("Exam Saved!")
                st.rerun()
    st.divider()
    rows = cursor.execute("SELECT subject, exam_date, exam_time, room FROM exam_schedule ORDER BY id DESC").fetchall()
    if rows:
        st.dataframe([{"Subject": r[0], "Date": r[1], "Time": r[2], "Room": r[3]} for r in rows], use_container_width=True)
    else:
        st.info("No exams found.")

elif menu == "Attendance":
    st.title("📅 Attendance")
    if st.session_state.role == "admin":
        st.subheader("📝 Mark Attendance")
        all_students = cursor.execute("SELECT full_name, email FROM app_users WHERE role='Student'").fetchall()
        if all_students:
            sel = st.selectbox("Select Student", [f"{s[0]} ({s[1]})" for s in all_students])
            sel_email = sel.split("(")[-1].replace(")", "")
            sel_name = sel.split(" (")[0]
            adate = st.date_input("Select Date", value=date.today())
            status = st.selectbox("Status", ["Present", "Absent"])
            if st.button("Save Attendance"):
                cursor.execute("INSERT INTO attendance (student_email, student_name, attendance_date, status) VALUES (?, ?, ?, ?) ON CONFLICT(student_email, attendance_date) DO UPDATE SET status=excluded.status", (sel_email, sel_name, str(adate), status))
                conn.commit()
                st.success("Attendance Saved!")
        else:
            st.info("No students found.")
    st.divider()
    st.subheader("📊 Attendance Records")
    if st.session_state.role == "admin":
        rows = cursor.execute("SELECT student_name, attendance_date, status FROM attendance ORDER BY id DESC").fetchall()
    else:
        rows = cursor.execute("SELECT student_name, attendance_date, status FROM attendance WHERE student_email=? ORDER BY id DESC", (st.session_state.user_email,)).fetchall()
    if rows:
        st.dataframe([{"Student": r[0], "Date": r[1], "Status": r[2]} for r in rows], use_container_width=True)
    else:
        st.info("No attendance records found.")

elif menu == "Quiz":
    st.title("📝 Quiz")
    qs = cursor.execute("SELECT id, question, option_a, option_b, option_c, option_d, correct_answer FROM quiz_questions").fetchall()
    if not qs:
        st.info("No quiz questions found.")
    else:
        answers = {}
        for q in qs:
            answers[q[0]] = st.radio(q[1], [f"A - {q[2]}", f"B - {q[3]}", f"C - {q[4]}", f"D - {q[5]}"], key=f"q{q[0]}")
        if st.button("Submit Quiz"):
            score = 0
            for q in qs:
                chosen = answers[q[0]].split(" - ")[0]
                if chosen == q[6]:
                    score += 1
            cursor.execute("INSERT INTO quiz_results (student_email, student_name, score, total, attempted_at) VALUES (?, ?, ?, ?, ?)", (st.session_state.user_email, st.session_state.user_name, score, len(qs), str(datetime.now())))
            conn.commit()
            st.success(f"Your Score: {score} / {len(qs)} 🎉")

elif menu == "Quiz Results":
    st.title("📊 Quiz Results")
    if st.session_state.role == "admin":
        rows = cursor.execute("SELECT student_name, score, total, attempted_at FROM quiz_results ORDER BY id DESC").fetchall()
    else:
        rows = cursor.execute("SELECT student_name, score, total, attempted_at FROM quiz_results WHERE student_email=? ORDER BY id DESC", (st.session_state.user_email,)).fetchall()
    if rows:
        st.dataframe([{"Student": r[0], "Score": r[1], "Total": r[2], "Date": r[3]} for r in rows], use_container_width=True)
    else:
        st.info("No quiz results yet.")

elif menu == "AI Chatbot":
    st.title("🤖 AI Chatbot - Ask Anything")
    q = st.text_input("Ask your question - e.g. Exam kab hai?")
    if st.button("Ask"):
        if q.strip():
            rows = cursor.execute("SELECT question, answer FROM chatbot_faq").fetchall()
            found = None
            for faq_q, faq_a in rows:
                if any(w.lower() in q.lower() for w in faq_q.split() if len(w) > 3):
                    found = faq_a
                    break
            if found:
                st.success(found)
            else:
                st.info("Sorry, iska answer mujhe nahi pata. Admin se pucho. Lekin Notes, Timetable, Exam, Attendance pages pe sab info hai.")
    st.divider()
    st.subheader("Common Questions")
    for fq, fa in cursor.execute("SELECT question, answer FROM chatbot_faq").fetchall():
        st.write(f"**Q: {fq}**")
        st.write(f"A: {fa}")
