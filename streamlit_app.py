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
    return hashlib.sha256(
        password.encode("utf-8")
    ).hexdigest()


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


# ==========================================
# DEFAULT ADMIN AND SAMPLE DATA
# ==========================================

def seed_data():

    cursor.execute("""
        INSERT INTO app_users
        (full_name, email, password_hash, role)
        VALUES (?, ?, ?, 'Admin')
        ON CONFLICT(email) DO UPDATE SET
            role = 'Admin'
    """, (
        "Campus Admin",
        "admin@campus.com",
        hash_password("Admin@123")
    ))

    count = cursor.execute(
        "SELECT COUNT(*) FROM quiz_questions"
    ).fetchone()[0]

    if count == 0:

        questions = [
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
