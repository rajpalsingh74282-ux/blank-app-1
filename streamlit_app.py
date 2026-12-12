import streamlit as st
import sqlite3
import hashlib

st.set_page_config(page_title="Smart Campus", page_icon="🎓", layout="wide")

# ---------- DATABASE ----------
conn = sqlite3.connect("campus.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    name TEXT,
    email TEXT PRIMARY KEY,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS notes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    subject TEXT,
    content TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS timetable (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    day TEXT,
    subject TEXT,
    time TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS exams (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    subject TEXT,
    exam_date TEXT,
    exam_time TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS quiz_results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT,
    score INTEGER,
    total INTEGER
)
""")

conn.commit()


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def verify_password(password, hashed):
    return hash_password(password) == hashed


# ---------- SESSION ----------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "student_name" not in st.session_state:
    st.session_state.student_name = ""

if "is_admin" not in st.session_state:
    st.session_state.is_admin = False


# ---------- LOGIN / REGISTER ----------
if not st.session_state.logged_in:

    st.title("🎓 Smart Campus AI Assistant")
    st.subheader("Your Digital Campus Companion")

    page = st.radio(
        "Select Option",
        ["Login", "Register", "Admin Login"],
        horizontal=True
    )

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
                    cursor.execute(
                        "INSERT INTO students (name, email, password) VALUES (?, ?, ?)",   
                        (
                            name.strip(),
                            email.strip().lower(),
                            hash_password(password)
                        )
                    )
                    conn.commit()
                    st.success("Account created! Please login.")

                except sqlite3.IntegrityError:
                    st.error("Email already registered.")

    elif page == "Login":

        st.header("🔐 Student Login")

        email = st.text_input("Email Address")
        password = st.text_input("Password", type="password")

        if st.button("Login"):

            cursor.execute(
                "SELECT name, password FROM students WHERE email=?",
                (email.strip().lower(),)
            )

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
        admin_password = st.text_input(
            "Admin Password", type="password"
        )

        if st.button("Admin Login"):

            saved_email = st.secrets.get("ADMIN_EMAIL", "")
            saved_password = st.secrets.get("ADMIN_PASSWORD", "")

            if (
                admin_email == saved_email
                and admin_password == saved_password
                and saved_email
                and saved_password
            ):

                st.session_state.logged_in = True
                st.session_state.student_name = "Admin"
                st.session_state.is_admin = True

                st.success("Admin Login Successful!")
                st.rerun()

            else:
                st.error("Invalid Admin Email or Password.")


# ---------- DASHBOARD ----------
else:

    st.sidebar.title("🎓 Smart Campus")

    st.sidebar.write(
        "Welcome, " + st.session_state.student_name
    )

    # ---------- ADMIN MENU ----------
    if st.session_state.is_admin:
        menu = st.sidebar.radio(
            "Admin Menu",
            [
                "Admin Dashboard",
                "Students",
                "Notes Management",
                "Timetable Management",
                "Exam Schedule",
                "Quiz Results",
                "Logout"
            ]
        )
    else:
        menu = st.sidebar.radio(
            "Student Menu",
            [
                "Dashboard",
                "My Courses",
                "Attendance",
                "Study Notes",
                "My Timetable",
                "Exam Schedule",
                "Logout"
            ]
        )
    # ---------- LOGOUT ----------
    if menu == "Logout":

        st.session_state.logged_in = False
        st.session_state.student_name = ""
        st.session_state.is_admin = False

        st.rerun()

    # ---------- ADMIN DASHBOARD ----------
    elif menu == "Admin Dashboard":

        st.title("👨‍💼 Admin Dashboard")
        st.success("Welcome to Smart Campus Admin Panel!")

        cursor.execute("SELECT COUNT(*) FROM students")
        total_students = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM notes")
        total_notes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM timetable")
        total_classes = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM exams")
        total_exams = cursor.fetchone()[0]

        col1, col2 = st.columns(2)
        col3, col4 = st.columns(2)

        col1.metric("👨‍🎓 Total Students", total_students)
        col2.metric("📚 Total Notes", total_notes)
        col3.metric("📅 Timetable Entries", total_classes)
        col4.metric("📝 Exam Entries", total_exams)

        st.info("Use the Admin Menu to manage your campus.")

    # ---------- STUDENTS ----------
    elif menu == "Students":

        st.title("👨‍🎓 Registered Students")

        cursor.execute(
            "SELECT name, email FROM students ORDER BY name"
        )

        students = cursor.fetchall()

        st.metric("Total Registered Students", len(students))

        if students:
            st.dataframe(
                [
                    {"Student Name": s[0], "Email": s[1]}
                    for s in students
                ],
                use_container_width=True
            )
        else:
            st.info("No students registered yet.")

    # ---------- NOTES MANAGEMENT ----------
    elif menu == "Notes Management":

        st.title("📚 Notes Management")

        with st.form("add_note"):

            title = st.text_input("Note Title")
            subject = st.text_input("Subject")
            content = st.text_area("Note Content")

            submitted = st.form_submit_button("Add Note")

            if submitted:

                if title.strip() and subject.strip() and content.strip():

                    cursor.execute(
                        "INSERT INTO notes(title, subject, content) VALUES (?, ?, ?)",
                        (title, subject, content)
                    )

                    conn.commit()
                    st.success("Note added successfully!")
                    st.rerun()

                else:
                    st.error("Please fill all fields.")

        st.subheader("Existing Notes")

        cursor.execute("SELECT * FROM notes")
        notes = cursor.fetchall()

        for note in notes:

            with st.expander(note[1] + " - " + note[2]):

                st.write(note[3])

                if st.button("Delete Note", key=f"note_{note[0]}"):

                    cursor.execute(
                        "DELETE FROM notes WHERE id=?",
                        (note[0],)
                    )

                    conn.commit()
                    st.rerun()

    # ---------- TIMETABLE MANAGEMENT ----------
    elif menu == "Timetable Management":

        st.title("📅 Timetable Management")

        with st.form("add_timetable"):

            day = st.selectbox(
                "Select Day",
                ["Monday", "Tuesday", "Wednesday",
                 "Thursday", "Friday", "Saturday"]
            )

            subject = st.text_input("Subject")
            time = st.text_input("Class Time")

            submitted = st.form_submit_button("Add Timetable")

            if submitted:

                if subject.strip() and time.strip():

                    cursor.execute(
                        "INSERT INTO timetable(day, subject, time) VALUES (?, ?, ?)",
                        (day, subject, time)
                    )

                    conn.commit()
                    st.success("Timetable added!")
                    st.rerun()

                else:
                    st.error("Please fill all fields.")

        st.subheader("Existing Timetable")

        cursor.execute("SELECT * FROM timetable")
        records = cursor.fetchall()

        for record in records:

            st.write(
                f"**{record[1]}** | {record[2]} | {record[3]}"
            )

            if st.button("Delete", key=f"time_{record[0]}"):

                cursor.execute(
                    "DELETE FROM timetable WHERE id=?",
                    (record[0],)
                )

                conn.commit()
                st.rerun()

    # ---------- EXAM SCHEDULE ----------
    elif menu == "Exam Schedule":

        st.title("📝 Exam Schedule Management")

        with st.form("add_exam"):

            subject = st.text_input("Exam Subject")
            exam_date = st.date_input("Exam Date")
            exam_time = st.text_input("Exam Time")

            submitted = st.form_submit_button("Add Exam")

            if submitted:

                if subject.strip() and exam_time.strip():

                    cursor.execute(
                        "INSERT INTO exams(subject, exam_date, exam_time) VALUES (?, ?, ?)",
                        (subject, str(exam_date), exam_time)
                    )

                    conn.commit()
                    st.success("Exam added successfully!")
                    st.rerun()

                else:
                    st.error("Please fill all fields.")

        st.subheader("Existing Exams")

        cursor.execute("SELECT * FROM exams")
        exams = cursor.fetchall()

        for exam in exams:

            st.write(
                f"**{exam[1]}** | {exam[2]} | {exam[3]}"
            )

            if st.button("Delete", key=f"exam_{exam[0]}"):

                cursor.execute(
                    "DELETE FROM exams WHERE id=?",
                    (exam[0],)
                )

                conn.commit()
                st.rerun()

    # ---------- QUIZ RESULTS ----------
    elif menu == "Quiz Results":

        st.title("📊 Quiz Results")

        cursor.execute("""
            SELECT student_name, score, total
            FROM quiz_results
            ORDER BY id DESC
        """)

        results = cursor.fetchall()

        if results:

            st.dataframe(
                [
                    {
                        "Student": r[0],
                        "Score": r[1],
                        "Total Marks": r[2]
                    }
                    for r in results
                ],
                use_container_width=True
            )

        else:
            st.info(
                "No quiz results saved yet. "
                "Quiz module ko results database se connect karna baaki hai."
            )

   # ---------- STUDENT DASHBOARD ----------
    elif menu == "Dashboard":

        st.title("🎓 Student Dashboard")
        st.success("Welcome, " + st.session_state.student_name)

        st.write("Welcome to Smart Campus AI Assistant!")

    elif menu == "My Courses":

        st.title("📚 My Courses")
        st.write("Courses yahan dikhenge.")

    elif menu == "Attendance":
        st.title("📅 Student Attendance")
        st.write("Mark and manage student attendance.")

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
    cursor.execute("SELECT student_name, attendance_date, status FROM attendance ORDER BY id DESC")
    records = cursor.fetchall()
    if records:
        st.dataframe(
            [{"Student": r[0], "Date": r[1], "Status": r[2]} for r in records],
            use_container_width=True
        )
    else:
        st.info("No attendance records found.")

    elif menu == "Study Notes":

        st.title("📖 Study Notes")

        cursor.execute("SELECT title, subject, content FROM notes")
        notes = cursor.fetchall()

        if notes:
            for note in notes:
                with st.expander(note[1] + " - " + note[0]):
                    st.write(note[2])
        else:
            st.info("No notes available yet.")

    elif menu == "My Timetable":

        st.title("📅 My Timetable")

        cursor.execute(
            "SELECT day, subject, time FROM timetable"
        )
        records = cursor.fetchall()

        if records:
            st.dataframe(
                [
                    {"Day": r[0], "Subject": r[1], "Time": r[2]}
                    for r in records
                ],
                use_container_width=True
            )
        else:
            st.info("Timetable is not available yet.")

    elif menu == "Exam Schedule":

        st.title("📝 Exam Schedule")

        cursor.execute(
            "SELECT subject, exam_date, exam_time FROM exams"
        )
        exams = cursor.fetchall()

        if exams:
            st.dataframe(
                [
                    {
                        "Subject": e[0],
                        "Date": e[1],
                        "Time": e[2]
                    }
                    for e in exams
                ],
                use_container_width=True
            )
        else:
            st.info("No exam schedule available yet.")
