import streamlit as st

st.set_page_config(
    page_title="Smart Campus AI",
    page_icon="🎓",
    layout="wide"
)

# Custom design
st.markdown("""
<style>
.main {
    background-color: #f4f7fc;
}
[data-testid="stSidebar"] {
    background-color: #14213d;
}
h1, h2, h3 {
    color: #14213d;
}
.stButton button {
    background-color: #2563eb;
    color: white;
    border-radius: 10px;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🎓 Smart Campus")
st.sidebar.write("Student Portal")

menu = st.sidebar.radio(
    "Navigation",
    ["Home", "Chatbot", "Notes",
     "Timetable", "Exam Schedule", "Quiz", "Admin"]
)

if menu == "Home":
    st.title("🎓 Smart Campus AI Assistant")
    st.subheader("Welcome to Your Digital Campus!")

    st.write(
        "One platform for all your college "
        "information and academic activities."
    )

    col1, col2 = st.columns(2)

    with col1:
        st.info("📚 Notes Management")
        st.info("📅 Class Timetable")
        st.info("🤖 AI College Chatbot")

    with col2:
        st.info("📝 Online Quiz")
        st.info("📢 Exam Notifications")
        st.info("⚙️ Admin Dashboard")

    st.success("Your Smart Campus Portal is ready!")

elif menu == "Chatbot":
    st.title("🤖 College Assistant")
    question = st.text_input("Ask a college question")
    if question:
        st.write("Chatbot module will be connected here.")

elif menu == "Notes":
    st.title("📚 Study Notes")
    st.write("Subject-wise notes will appear here.")

elif menu == "Timetable":
    st.title("📅 Class Timetable")
    st.write("Your class schedule will appear here.")

elif menu == "Exam Schedule":
    st.title("📝 Examination Schedule")
    st.write("Upcoming examination details will appear here.")

elif menu == "Quiz":
    st.title("🎯 Online Quiz")
    st.write("Practice your MCQ questions here.")

elif menu == "Admin":
    st.title("⚙️ Admin Dashboard")
    st.write("Admin management panel will appear here.")
