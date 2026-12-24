
# Student Performance Analyzer

A Python-based web application built with Streamlit to manage student records and analyze academic performance.

## Features

- Add and manage student records.
- Validate student names and marks.
- Prevent duplicate student names.
- Calculate total marks, percentages, grades, and pass/fail results.
- View individual student performance reports.
- Analyze average marks by subject.
- Visualize grade distribution.
- View class performance statistics.
- Export student records and analysis reports to Excel.

## Technologies Used

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- OpenPyXL

## Grading System

| Percentage | Grade |
|---|---|
| 80% and above | A |
| 70%–79% | B |
| 60%–69% | C |
| 50%–59% | D |
| Below 50% | F |

A student passes only when they score at least 50 marks in every subject.

## Run Locally

1. Clone this repository.
2. Install the required packages:

   `pip install -r requirements.txt`

3. Start the application:

   `streamlit run app.py`

## Data Storage

Student records are stored in a local CSV file. The cloud demonstration version is intended for portfolio purposes and does not provide guaranteed permanent data storage.

## Project Purpose

This project demonstrates practical skills in Python programming, data management, data analysis, and interactive dashboard development.
