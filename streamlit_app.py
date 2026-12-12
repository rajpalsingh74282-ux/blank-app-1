import streamlit as st
import sqlite3
import hashlib
from datetime import date, datetime

# -------------------------------------------------
# SMART CAMPUS AI ASSISTANT
# Python + Streamlit + SQLite
# -------------------------------------------------

st.set_page_config(
    page_title="Smart Campus AI Assistant",
    page_icon="🎓",
    layout="wide"
)

DB_NAME = "smart_campus.db"


# ---------- DATABASE ----------
def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


conn = get_connection()
cursor = conn.cursor()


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


def hash_password(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def seed_data():

    cursor.execute("""
        INSERT INTO app_users
        (full_name, email, password_hash, role)
        VALUES (?, ?, ?, 'Admin')
        ON CONFLICT(email) DO UPDATE SET role = 'Admin'
    """, (
        "Campus Admin",
        "admin@campus.com",
        hash_password("Admin@123")
    ))
    if not admin:
        cursor.execute("""
            INSERT INTO app_users (full_name, email, password_hash, role)
            VALUES (?, ?, ?, ?)
        """, (
            "Campus Admin",
            "admin@campus.com",
            hash_password("Admin@123"),
            "Admin"
        ))

    # Sample quiz questions are inserted only when the table is empty.
    count = cursor.execute(
        "SELECT COUNT(*) FROM quiz_questions"
    ).fetchone()[0]

    if count == 0:
        sample_questions = [
            (
                "Which language is used in this project?",
                "Java", "Python", "C++", "PHP", "B"
            ),
            (
                "Which database is used in this project?",
                "Oracle", "MongoDB", "SQLite", "Redis", "C"
            ),
            (
                "What does DBMS stand for?",
                "Database Management System",
                "Data Backup Management Software",
                "Digital Base Management System",
                "Database Machine System", "A"
            )
        ]
        cursor.executemany("""
            INSERT INTO quiz_questions
            (question, option_a, option_b, option_c, option_d, correct_answer)
            VALUES (?, ?, ?, ?, ?, ?)
        """, sample_questions)

    faq_count = cursor.execute(
        "SELECT COUNT(*) FROM chatbot_faq"
    ).fetchone()[0]

    if faq_count == 0:
        sample_faqs = [
            ("library", "The library is available during college working hours. Please confirm exact timings with the college office."),
            ("attendance", "You can check your attendance from the Attendance section of this application."),
            ("exam", "Please open Exam Schedule to view the exam dates entered by the administrator."),
            ("timetable", "Please open Timetable to view your class schedule."),
            ("notes", "Study material is available in the Study Notes section.")
        ]
        cursor.executemany(
            "INSERT INTO chatbot_faq (question, answer) VALUES (?, ?)",
            sample_faqs
        )

    conn.commit()


create_tables()
seed_data()


# ---------- HELPERS ----------
def get_user(email):
    return cursor.execute(
        "SELECT full_name, email, role FROM app_users WHERE email = ?",
        (email,)
    ).fetchone()


def show_login():
    st.title("🎓 Smart Campus AI Assistant")
    st.write("Login to access your campus services.")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form"):
            email = st.text_input("Email address").strip().lower()
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)

        if submitted:
            row = cursor.execute("""
                SELECT full_name, email, role
                FROM app_users
                WHERE email = ? AND password_hash = ?
            """, (email, hash_password(password))).fetchone()

            if row:
                st.session_state["user"] = {
                    "name": row[0],
                    "email": row[1],
                    "role": row[2]
                }
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid email or password.")

    with register_tab:
        with st.form("register_form"):
            name = st.text_input("Full name")
            new_email = st.text_input("Email").strip().lower()
            new_password = st.text_input("Create password", type="password")
            confirm_password = st.text_input("Confirm password", type="password")
            register = st.form_submit_button("Create account", use_container_width=True)

        if register:
            if not name.strip() or not new_email or not new_password:
                st.warning("Please fill in all fields.")
            elif "@" not in new_email:
                st.warning("Please enter a valid email address.")
            elif len(new_password) < 6:
                st.warning("Password must contain at least 6 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                try:
                    cursor.execute("""
                        INSERT INTO app_users (full_name, email, password_hash, role)
                        VALUES (?, ?, ?, 'Student')
                    """, (name.strip(), new_email, hash_password(new_password)))
                    conn.commit()
                    st.success("Registration successful. Please login.")
                except sqlite3.IntegrityError:
                    st.error("This email is already registered.")


# ---------- PAGE: DASHBOARD ----------
def dashboard(user):
    st.title("🏫 Student Dashboard")
    st.subheader(f"Welcome, {user['name']}!")

    total_notes = cursor.execute(
        "SELECT COUNT(*) FROM campus_notes"
    ).fetchone()[0]
    total_questions = cursor.execute(
        "SELECT COUNT(*) FROM quiz_questions"
    ).fetchone()[0]
    attendance_count = cursor.execute("""
        SELECT COUNT(*) FROM attendance WHERE student_email = ?
    """, (user["email"],)).fetchone()[0]
    quiz_count = cursor.execute("""
        SELECT COUNT(*) FROM quiz_results WHERE student_email = ?
    """, (user["email"],)).fetchone()[0]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Study Notes", total_notes)
    c2.metric("Quiz Questions", total_questions)
    c3.metric("Attendance Entries", attendance_count)
    c4.metric("Quizzes Attempted", quiz_count)

    st.info("Use the menu on the left to open campus services.")
    st.markdown("### Available services")
    st.write("📚 Study Notes  ·  📅 Timetable  ·  📝 Exam Schedule")
    st.write("📊 Attendance  ·  🧠 Online Quiz  ·  🤖 Campus Assistant")


# ---------- PAGE: CHATBOT ----------
def chatbot_page():
    st.title("🤖 Campus Assistant")
    st.write("Ask about notes, timetable, exams, attendance or campus facilities.")

    question = st.text_input("Type your question")
    if st.button("Ask Assistant"):
        if not question.strip():
            st.warning("Please type a question.")
        else:
            faqs = cursor.execute(
                "SELECT question, answer FROM chatbot_faq"
            ).fetchall()
            query_words = set(question.lower().split())
            best_answer = None
            best_score = 0

            for faq_question, answer in faqs:
                faq_words = set(faq_question.lower().split())
                score = len(query_words.intersection(faq_words))
                if faq_question.lower() in question.lower():
                    score += 3
                if score > best_score:
                    best_score = score
                    best_answer = answer

            if best_answer and best_score > 0:
                st.success(best_answer)
            else:
                st.info(
                    "I don't have that information yet. "
                    "Please contact the college office or ask the administrator to add an FAQ."
                )

    with st.expander("Sample questions"):
        st.write("- Where can I find notes?")
        st.write("- How can I check attendance?")
        st.write("- When are exams?")
        st.write("- Where is the timetable?")


# ---------- PAGE: NOTES ----------
def notes_page():
    st.title("📚 Study Notes")
    search = st.text_input("Search notes by title or subject")

    rows = cursor.execute("""
        SELECT title, subject, content, created_at
        FROM campus_notes
        WHERE title LIKE ? OR subject LIKE ?
        ORDER BY id DESC
    """, (f"%{search}%", f"%{search}%")).fetchall()

    if rows:
        for title, subject, content, created_at in rows:
            with st.expander(f"{title} — {subject or 'General'}"):
                st.write(content)
                st.caption(f"Added: {created_at}")
    else:
        st.info("No notes found. The administrator can add notes.")


# ---------- PAGE: TIMETABLE ----------
def timetable_page():
    st.title("📅 Class Timetable")
    rows = cursor.execute("""
        SELECT day, start_time, end_time, subject, room
        FROM campus_timetable
        ORDER BY
        CASE day
            WHEN 'Monday' THEN 1 WHEN 'Tuesday' THEN 2
            WHEN 'Wednesday' THEN 3 WHEN 'Thursday' THEN 4
            WHEN 'Friday' THEN 5 WHEN 'Saturday' THEN 6
            ELSE 7
        END, start_time
    """).fetchall()

    if rows:
        st.dataframe([
            {
                "Day": r[0],
                "Start": r[1],
                "End": r[2],
                "Subject": r[3],
                "Room": r[4] or "-"
            } for r in rows
        ], use_container_width=True)
    else:
        st.info("Timetable has not been added yet.")


# ---------- PAGE: EXAM SCHEDULE ----------
def exam_page():
    st.title("📝 Exam Schedule")
    rows = cursor.execute("""
        SELECT subject, exam_date, exam_time, room
        FROM exam_schedule ORDER BY exam_date
    """).fetchall()

    if rows:
        st.dataframe([
            {
                "Subject": r[0],
                "Date": r[1],
                "Time": r[2] or "-",
                "Room": r[3] or "-"
            } for r in rows
        ], use_container_width=True)
    else:
        st.info("Exam schedule has not been added yet.")


# ---------- PAGE: ATTENDANCE ----------
def attendance_page(user):
    st.title("📊 Attendance")
    st.write("Mark attendance and view your attendance summary.")

    selected_date = st.date_input("Attendance date", value=date.today())
    status = st.radio("Status", ["Present", "Absent"], horizontal=True)

    if st.button("Save My Attendance"):
        try:
            cursor.execute("""
                INSERT INTO attendance
                (student_email, student_name, attendance_date, status)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(student_email, attendance_date)
                DO UPDATE SET status = excluded.status,
                              student_name = excluded.student_name
            """, (
                user["email"], user["name"], str(selected_date), status
            ))
            conn.commit()
            st.success("Attendance saved successfully.")
        except sqlite3.Error as e:
            st.error(f"Could not save attendance: {e}")

    rows = cursor.execute("""
        SELECT attendance_date, status
        FROM attendance
        WHERE student_email = ?
        ORDER BY attendance_date DESC
    """, (user["email"],)).fetchall()

    total = len(rows)
    present = sum(1 for r in rows if r[1] == "Present")
    absent = sum(1 for r in rows if r[1] == "Absent")
    percentage = (present / total * 100) if total else 0

    a, b, c, d = st.columns(4)
    a.metric("Total", total)
    b.metric("Present", present)
    c.metric("Absent", absent)
    d.metric("Attendance %", f"{percentage:.1f}%")

    st.subheader("My Attendance Records")
    if rows:
        st.dataframe([
            {"Date": r[0], "Status": r[1]} for r in rows
        ], use_container_width=True)
    else:
        st.info("No attendance records found.")

    st.caption(
        "Note: This student self-marking mode is suitable for a project demo. "
        "For official attendance, only an authorized teacher/admin should mark attendance."
    )


# ---------- PAGE: QUIZ ----------
def quiz_page(user):
    st.title("🧠 Online Quiz")
    questions = cursor.execute("""
        SELECT id, question, option_a, option_b, option_c, option_d
        FROM quiz_questions ORDER BY id
    """).fetchall()

    if not questions:
        st.info("No quiz questions are available.")
        return

    st.write(f"Total questions: {len(questions)}")
    with st.form("quiz_form"):
        answers = {}
        for index, q in enumerate(questions, start=1):
            st.markdown(f"**Q{index}. {q[1]}**")
            answers[q[0]] = st.radio(
                "Choose your answer",
                ["A", "B", "C", "D"],
                format_func=lambda x: {
                    "A": f"A. {q[2]}",
                    "B": f"B. {q[3]}",
                    "C": f"C. {q[4]}",
                    "D": f"D. {q[5]}"
                }[x],
                key=f"question_{q[0]}",
                horizontal=False
            )
        submitted = st.form_submit_button("Submit Quiz")

    if submitted:
        score = 0
        for q in questions:
            if answers.get(q[0]) == cursor.execute(
                "SELECT correct_answer FROM quiz_questions WHERE id = ?",
                (q[0],)
            ).fetchone()[0]:
                score += 1

        cursor.execute("""
            INSERT INTO quiz_results
            (student_email, student_name, score, total, attempted_at)
            VALUES (?, ?, ?, ?, ?)
        """, (
            user["email"], user["name"], score, len(questions),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        conn.commit()
        st.session_state["last_quiz_result"] = (score, len(questions))
        st.success(f"Quiz submitted! Your score is {score}/{len(questions)}.")

    if "last_quiz_result" in st.session_state:
        score, total = st.session_state["last_quiz_result"]
        st.metric("Last quiz score", f"{score}/{total}")


# ---------- PAGE: QUIZ RESULTS ----------
def quiz_results_page(user):
    st.title("📈 Quiz Results")
    if user["role"] == "Admin":
        rows = cursor.execute("""
            SELECT student_name, student_email, score, total, attempted_at
            FROM quiz_results ORDER BY id DESC
        """).fetchall()
    else:
        rows = cursor.execute("""
            SELECT student_name, student_email, score, total, attempted_at
            FROM quiz_results WHERE student_email = ? ORDER BY id DESC
        """, (user["email"],)).fetchall()

    if rows:
        st.dataframe([
            {
                "Student": r[0],
                "Email": r[1],
                "Score": r[2],
                "Total Marks": r[3],
                "Date": r[4],
                "Percentage": f"{(r[2] / r[3] * 100):.1f}%" if r[3] else "0%"
            } for r in rows
        ], use_container_width=True)
    else:
        st.info("No quiz results found.")


# ---------- PAGE: ADMIN ----------
def admin_page():
    st.title("🛠️ Admin Dashboard")
    st.write("Manage campus content and student records.")

    tab_notes, tab_timetable, tab_exams, tab_quiz, tab_faq, tab_attendance, tab_users = st.tabs([
        "Add Notes", "Timetable", "Exam Schedule", "Quiz Questions",
        "Chatbot FAQs", "Attendance", "Students"
    ])

    with tab_notes:
        st.subheader("Add Study Notes")
        with st.form("add_note_form"):
            title = st.text_input("Note title")
            subject = st.text_input("Subject")
            content = st.text_area("Notes content", height=150)
            save_note = st.form_submit_button("Add Note")
        if save_note:
            if title.strip() and content.strip():
                cursor.execute("""
                    INSERT INTO campus_notes (title, subject, content, created_at)
                    VALUES (?, ?, ?, ?)
                """, (title.strip(), subject.strip(), content.strip(), str(date.today())))
                conn.commit()
                st.success("Note added.")
            else:
                st.warning("Title and content are required.")

        notes = cursor.execute(
            "SELECT id, title, subject FROM campus_notes ORDER BY id DESC"
        ).fetchall()
        for note in notes:
            col1, col2 = st.columns([4, 1])
            col1.write(f"{note[1]} ({note[2] or 'General'})")
            if col2.button("Delete", key=f"del_note_{note[0]}"):
                cursor.execute("DELETE FROM campus_notes WHERE id = ?", (note[0],))
                conn.commit()
                st.rerun()

    with tab_timetable:
        st.subheader("Add Timetable Entry")
        with st.form("timetable_form"):
            day = st.selectbox("Day", [
                "Monday", "Tuesday", "Wednesday", "Thursday",
                "Friday", "Saturday", "Sunday"
            ])
            start = st.text_input("Start time (e.g. 09:00 AM)")
            end = st.text_input("End time (e.g. 10:00 AM)")
            subject = st.text_input("Subject", key="tt_subject")
            room = st.text_input("Room")
            save_tt = st.form_submit_button("Add Timetable Entry")
        if save_tt:
            if subject.strip() and start.strip() and end.strip():
                cursor.execute("""
                    INSERT INTO campus_timetable
                    (day, start_time, end_time, subject, room)
                    VALUES (?, ?, ?, ?, ?)
                """, (day, start, end, subject.strip(), room.strip()))
                conn.commit()
                st.success("Timetable entry added.")
            else:
                st.warning("Subject and both times are required.")

        tt_rows = cursor.execute(
            "SELECT id, day, subject, start_time FROM campus_timetable ORDER BY id DESC"
        ).fetchall()
        for item in tt_rows:
            col1, col2 = st.columns([4, 1])
            col1.write(f"{item[1]} — {item[2]} ({item[3]})")
            if col2.button("Delete", key=f"del_tt_{item[0]}"):
                cursor.execute("DELETE FROM campus_timetable WHERE id = ?", (item[0],))
                conn.commit()
                st.rerun()

    with tab_exams:
        st.subheader("Add Exam")
        with st.form("exam_form"):
            subject = st.text_input("Exam subject")
            exam_date = st.date_input("Exam date", key="exam_date")
            exam_time = st.text_input("Exam time")
            room = st.text_input("Exam room")
            save_exam = st.form_submit_button("Add Exam")
        if save_exam:
            if subject.strip():
                cursor.execute("""
                    INSERT INTO exam_schedule (subject, exam_date, exam_time, room)
                    VALUES (?, ?, ?, ?)
                """, (subject.strip(), str(exam_date), exam_time.strip(), room.strip()))
                conn.commit()
                st.success("Exam added.")
            else:
                st.warning("Subject is required.")

        exam_rows = cursor.execute(
            "SELECT id, subject, exam_date FROM exam_schedule ORDER BY exam_date"
        ).fetchall()
        for item in exam_rows:
            col1, col2 = st.columns([4, 1])
            col1.write(f"{item[1]} — {item[2]}")
            if col2.button("Delete", key=f"del_exam_{item[0]}"):
                cursor.execute("DELETE FROM exam_schedule WHERE id = ?", (item[0],))
                conn.commit()
                st.rerun()

    with tab_quiz:
        st.subheader("Add Quiz Question")
        with st.form("quiz_admin_form"):
            question = st.text_area("Question")
            option_a = st.text_input("Option A")
            option_b = st.text_input("Option B")
            option_c = st.text_input("Option C")
            option_d = st.text_input("Option D")
            correct = st.selectbox("Correct answer", ["A", "B", "C", "D"])
            save_question = st.form_submit_button("Add Question")
        if save_question:
            if all(x.strip() for x in [question, option_a, option_b, option_c, option_d]):
                cursor.execute("""
                    INSERT INTO quiz_questions
                    (question, option_a, option_b, option_c, option_d, correct_answer)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (question.strip(), option_a.strip(), option_b.strip(),
                      option_c.strip(), option_d.strip(), correct))
                conn.commit()
                st.success("Question added.")
            else:
                st.warning("Please fill in the question and all options.")

        q_rows = cursor.execute(
            "SELECT id, question FROM quiz_questions ORDER BY id DESC"
        ).fetchall()
        for item in q_rows:
            col1, col2 = st.columns([4, 1])
            col1.write(item[1])
            if col2.button("Delete", key=f"del_q_{item[0]}"):
                cursor.execute("DELETE FROM quiz_questions WHERE id = ?", (item[0],))
                conn.commit()
                st.rerun()

    with tab_faq:
        st.subheader("Add Chatbot FAQ")
        with st.form("faq_form"):
            faq_question = st.text_input("Keyword or question (e.g. library)")
            faq_answer = st.text_area("Answer")
            save_faq = st.form_submit_button("Add FAQ")
        if save_faq:
            if faq_question.strip() and faq_answer.strip():
                cursor.execute("""
                    INSERT INTO chatbot_faq (question, answer) VALUES (?, ?)
                """, (faq_question.strip().lower(), faq_answer.strip()))
                conn.commit()
                st.success("FAQ added.")
            else:
                st.warning("Both question and answer are required.")

        faq_rows = cursor.execute(
            "SELECT id, question, answer FROM chatbot_faq ORDER BY id DESC"
        ).fetchall()
        for item in faq_rows:
            with st.expander(item[1]):
                st.write(item[2])
                if st.button("Delete FAQ", key=f"del_faq_{item[0]}"):
                    cursor.execute("DELETE FROM chatbot_faq WHERE id = ?", (item[0],))
                    conn.commit()
                    st.rerun()

    with tab_attendance:
        st.subheader("Attendance overview")
        attendance_rows = cursor.execute("""
            SELECT student_name, student_email, attendance_date, status
            FROM attendance ORDER BY attendance_date DESC
        """).fetchall()
        if attendance_rows:
            st.dataframe([
                {"Student": r[0], "Email": r[1], "Date": r[2], "Status": r[3]}
                for r in attendance_rows
            ], use_container_width=True)
        else:
            st.info("No attendance records yet.")

    with tab_users:
        st.subheader("Registered students")
        users = cursor.execute("""
            SELECT full_name, email, role FROM app_users ORDER BY full_name
        """).fetchall()
        if users:
            st.dataframe([
                {"Name": r[0], "Email": r[1], "Role": r[2]} for r in users
            ], use_container_width=True)


# ---------- MAIN APP ----------
if "user" not in st.session_state:
    show_login()
else:
    user = st.session_state["user"]

    st.sidebar.title("🎓 Smart Campus")
    st.sidebar.write(f"**{user['name']}**")
    st.sidebar.caption(user["role"])

    if user["role"] == "Admin":
        menu_items = [
            "Dashboard", "Campus Assistant", "Study Notes", "Timetable",
            "Exam Schedule", "Attendance", "Online Quiz", "Quiz Results",
            "Admin Dashboard"
        ]
    else:
        menu_items = [
            "Dashboard", "Campus Assistant", "Study Notes", "Timetable",
            "Exam Schedule", "Attendance", "Online Quiz", "Quiz Results"
        ]

    menu = st.sidebar.radio("Navigation", menu_items)

    if st.sidebar.button("Logout", use_container_width=True):
        del st.session_state["user"]
        st.rerun()

    if menu == "Dashboard":
        dashboard(user)
    elif menu == "Campus Assistant":
        chatbot_page()
    elif menu == "Study Notes":
        notes_page()
    elif menu == "Timetable":
        timetable_page()
    elif menu == "Exam Schedule":
        exam_page()
    elif menu == "Attendance":
        attendance_page(user)
    elif menu == "Online Quiz":
        quiz_page(user)
    elif menu == "Quiz Results":
        quiz_results_page(user)
    elif menu == "Admin Dashboard":
        admin_page()

conn.close()
