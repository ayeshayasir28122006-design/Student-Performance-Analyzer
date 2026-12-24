
import os
import pandas as pd
import numpy as np

FILE_NAME = "students.csv"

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


def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=COLUMNS)

    try:
        df = pd.read_csv(FILE_NAME)
        for column in COLUMNS:
            if column not in df.columns:
                df[column] = None
        return df[COLUMNS]
    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame(columns=COLUMNS)


def save_data(df):
    df.to_csv(FILE_NAME, index=False)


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


def create_student(name, english, computer, math, student_id=None):
    marks = [english, computer, math]

    if not name.strip():
        raise ValueError("Student name cannot be empty.")

    if any(mark < 0 or mark > 100 for mark in marks):
        raise ValueError("Marks must be between 0 and 100.")

    if student_id is None:
        df = load_data()
        student_id = (
            int(pd.to_numeric(df["student_id"], errors="coerce").max()) + 1
            if not df.empty and df["student_id"].notna().any()
            else 1
        )

    total = sum(marks)
    percentage = total / 3
    grade = calculate_grade(percentage)
    result = "Pass" if all(mark >= 50 for mark in marks) else "Fail"

    return {
        "student_id": student_id,
        "name": name.strip(),
        "english": english,
        "computer": computer,
        "math": math,
        "total": total,
        "percentage": round(percentage, 2),
        "grade": grade,
        "result": result
    }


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
        "standard_deviation": round(percentages.std(), 2) if len(df) > 1 else 0
    }


def export_excel(df, filename="performance_report.xlsx"):
    with pd.ExcelWriter(filename, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Student Records", index=False)

        stats = get_statistics(df)
        summary = pd.DataFrame(
            list(stats.items()),
            columns=["Metric", "Value"]
        )
        summary.to_excel(writer, sheet_name="Class Summary", index=False)

        subjects = ["english", "computer", "math"]
        subject_data = pd.DataFrame({
            "Subject": subjects,
            "Average Marks": [
                pd.to_numeric(df[s], errors="coerce").mean()
                if not df.empty else 0
                for s in subjects
            ]
        })
        subject_data.to_excel(
            writer, sheet_name="Subject Analysis", index=False
        )

    return filename
