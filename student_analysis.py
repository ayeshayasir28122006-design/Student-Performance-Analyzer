import pandas as pd
import streamlit as st
from supabase import create_client


COLUMNS = [
    "student_id",
    "name",
    "english",
    "computer",
    "math",
    "total",
    "percentage",
    "grade",
    "result"
]


@st.cache_resource
def get_supabase_client():
    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SECRET_KEY"]
    )


def load_data():
    response = (
        get_supabase_client()
        .table("students")
        .select("*")
        .order("student_id")
        .execute()
    )

    records = response.data or []

    if not records:
        return pd.DataFrame(columns=COLUMNS)

    df = pd.DataFrame(records)

    return df[COLUMNS]


def calculate_grade(percentage):
    if percentage >= 80:
        return "A"
    elif percentage >= 70:
        return "B"
    elif percentage >= 60:
        return "C"
    elif percentage >= 50:
        return "D"
    return "F"


def create_student(name, english, computer, math):
    marks = [int(english), int(computer), int(math)]

    if not name.strip():
        raise ValueError("Student name cannot be empty.")

    if any(mark < 0 or mark > 100 for mark in marks):
        raise ValueError("Marks must be between 0 and 100.")

    total = sum(marks)
    percentage = total / 3

    return {
        "name": name.strip(),
        "english": marks[0],
        "computer": marks[1],
        "math": marks[2],
        "total": total,
        "percentage": round(percentage, 2),
        "grade": calculate_grade(percentage),
        "result": "Pass" if all(mark >= 50 for mark in marks) else "Fail"
    }


def insert_student(name, english, computer, math):
    student = create_student(name, english, computer, math)

    response = (
        get_supabase_client()
        .table("students")
        .insert(student)
        .execute()
    )

    if not response.data:
        raise Exception("Student could not be added.")

    return response.data[0]


def delete_student(student_id):
    (
        get_supabase_client()
        .table("students")
        .delete()
        .eq("student_id", int(student_id))
        .execute()
    )


def get_statistics(df):
    if df.empty:
        return {
            "total_students": 0,
            "average": 0,
            "highest": 0,
            "lowest": 0,
            "passed": 0,
            "failed": 0,
            "top_student": "N/A",
            "lowest_student": "N/A",
            "median": 0,
            "standard_deviation": 0
        }

    percentages = pd.to_numeric(df["percentage"], errors="coerce")

    top_index = percentages.idxmax()
    lowest_index = percentages.idxmin()

    return {
        "total_students": len(df),
        "average": round(percentages.mean(), 2),
        "highest": round(percentages.max(), 2),
        "lowest": round(percentages.min(), 2),
        "passed": int((df["result"] == "Pass").sum()),
        "failed": int((df["result"] == "Fail").sum()),
        "top_student": str(df.loc[top_index, "name"]),
        "lowest_student": str(df.loc[lowest_index, "name"]),
        "median": round(percentages.median(), 2),
        "standard_deviation": round(percentages.std(), 2)
        if len(df) > 1 else 0
    }


def export_excel(df, filename="performance_report.xlsx"):
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:

        df.to_excel(
            writer,
            sheet_name="Student Records",
            index=False
        )

        stats = get_statistics(df)

        summary = pd.DataFrame(
            list(stats.items()),
            columns=["Metric", "Value"]
        )

        summary.to_excel(
            writer,
            sheet_name="Class Summary",
            index=False
        )

        subjects = ["english", "computer", "math"]

        subject_data = pd.DataFrame({
            "Subject": subjects,
            "Average Marks": [
                pd.to_numeric(df[subject], errors="coerce").mean()
                if not df.empty else 0
                for subject in subjects
            ]
        })

        subject_data.to_excel(
            writer,
            sheet_name="Subject Analysis",
            index=False
        )

    return filename