import streamlit as st
import pandas as pd


def get_grade(mark):
    if mark >= 90:
        return "A"
    elif mark >= 80:
        return "B"
    elif mark >= 70:
        return "C"
    elif mark >= 60:
        return "D"
    else:
        return "E"


# Initialize session state
if "students" not in st.session_state:
    st.session_state.students = []

st.title("🎓 Student Grade Manager")

st.subheader("Add Student")

name = st.text_input("Student Name")
mark = st.number_input(
    "Student Mark",
    min_value=0.0,
    max_value=100.0,
    step=1.0
)

if st.button("Add Student"):

    duplicate = any(
        student["Name"].lower() == name.lower()
        for student in st.session_state.students
    )

    if not name:
        st.error("Please enter a student name.")

    elif duplicate:
        st.error("Student already exists.")

    else:
        grade = get_grade(mark)

        st.session_state.students.append(
            {
                "Name": name,
                "Mark": mark,
                "Grade": grade
            }
        )

        st.success(f"{name} added successfully!")

# Display results
if st.session_state.students:

    st.subheader("Student Report")

    df = pd.DataFrame(st.session_state.students)

    st.dataframe(df, use_container_width=True)

    highest = df["Mark"].max()
    lowest = df["Mark"].min()
    average = df["Mark"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric("Highest Mark", highest)
    col2.metric("Lowest Mark", lowest)
    col3.metric("Average Mark", round(average, 2))