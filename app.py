
import streamlit as st
import pandas as pd
import plotly.express as px

from student_analysis import (
    load_data,
    save_data,
    create_student,
    get_statistics,
    export_excel
)

# ---------- PAGE SETTINGS ----------

st.set_page_config(
    page_title="Student Performance Analyzer",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------- DESIGN ----------

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #FFFFFF;
    color: #252525;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #252B33;
}

[data-testid="stSidebar"] * {
    color: #F3F0EA !important;
}

/* Headings */
.main-title {
    color: #542B3A;
    font-size: 34px;
    font-weight: 700;
    margin-bottom: 4px;
}

.subtitle {
    color: #34495E;
    font-size: 14px;
    margin-bottom: 28px;
}

.section-title {
    color: #542B3A;
    font-size: 22px;
    font-weight: 700;
    margin: 22px 0 12px 0;
}

/* Metric cards */
.metric-card {
    background: #FFFFFF;
    border: 1px solid #DED9D1;
    border-left: 4px solid #542B3A;
    padding: 18px 20px;
    border-radius: 7px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.metric-label {
    color: #34495E;
    font-size: 13px;
}

.metric-value {
    color: #252525;
    font-size: 27px;
    font-weight: 700;
    margin-top: 5px;
}

/* Input fields */
.stTextInput label,
.stNumberInput label,
.stSelectbox label {
    color: #252525 !important;
    font-weight: 600 !important;
}

.stTextInput input,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #252525 !important;
    border: 1px solid #68717C !important;
    -webkit-text-fill-color: #252525 !important;
}

.stTextInput input::placeholder {
    color: #555555 !important;
    opacity: 1 !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    border: 1px solid #68717C !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #252525 !important;
}

/* Dropdown menu */
div[data-baseweb="popover"],
div[data-baseweb="popover"] ul,
div[data-baseweb="popover"] li {
    background-color: #FFFFFF !important;
    color: #252525 !important;
}

div[data-baseweb="popover"] li:hover {
    background-color: #EAE6E2 !important;
}

/* Buttons */
.stButton button,
.stFormSubmitButton button {
    background: #542B3A !important;
    color: #FFFFFF !important;
    border-radius: 5px;
    border: none;
}

.stButton button:hover,
.stFormSubmitButton button:hover {
    background: #704052 !important;
    color: #FFFFFF !important;
}

/* Tables */
div[data-testid="stDataFrame"] {
    border: 1px solid #DED9D1;
    border-radius: 7px;
}

/* General text */
.stApp p,
.stApp span,
.stApp label {
    color: inherit;
}

hr {
    border-color: #DED9D1;
}
</style>
""", unsafe_allow_html=True)


# ---------- DATA ----------

df = load_data()

if "page" not in st.session_state:
    st.session_state.page = "Overview"


# ---------- REUSABLE FUNCTIONS ----------

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def page_header(title, description):
    st.markdown(
        f'<div class="main-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )


def show_empty_message():
    st.info(
        "There are no student records yet. Add students to begin your analysis."
    )


def style_chart(fig):
    fig.update_layout(
        plot_bgcolor="#FFFFFF",
        paper_bgcolor="#FFFFFF",
        font=dict(
            family="DM Sans",
            color="#252525",
            size=14
        ),
        xaxis=dict(
            tickfont=dict(color="#252525", size=15),
            title_font=dict(color="#252525", size=15),
            showgrid=False
        ),
        yaxis=dict(
            tickfont=dict(color="#252525", size=14),
            title_font=dict(color="#252525", size=15),
            gridcolor="#D5D5D5",
            zerolinecolor="#BDBDBD"
        ),
        margin=dict(l=20, r=20, t=35, b=20)
    )
    return fig


# ---------- SIDEBAR ----------

with st.sidebar:
    st.markdown("## STUDENT RECORDS")
    st.caption("ACADEMIC MANAGEMENT SYSTEM")
    st.divider()

    pages = [
        "Overview",
        "Student Directory",
        "Add Student",
        "Individual Report",
        "Subject Analysis",
        "Grade Distribution",
        "Reports & Exports"
    ]

    for page in pages:
        if st.button(
            page,
            key="nav_" + page,
            use_container_width=True
        ):
            st.session_state.page = page

    st.divider()
    st.caption("STUDENT PERFORMANCE ANALYZER")
    st.caption("Academic Data Management")


page = st.session_state.page
df = load_data()


# ---------- OVERVIEW ----------

if page == "Overview":

    page_header(
        "Academic Overview",
        "A summary of student records and classroom performance."
    )

    if df.empty:
        show_empty_message()

    else:
        stats = get_statistics(df)

        c1, c2, c3, c4 = st.columns(4)

        with c1:
            metric_card("TOTAL STUDENTS", stats["total_students"])

        with c2:
            metric_card("CLASS AVERAGE", f'{stats["average"]:.2f}%')

        with c3:
            metric_card("PASSED STUDENTS", stats["passed"])

        with c4:
            metric_card("FAILED STUDENTS", stats["failed"])

        st.markdown(
            '<div class="section-title">Class Performance</div>',
            unsafe_allow_html=True
        )

        left, right = st.columns(2)

        with left:
            st.subheader("Average Marks by Subject")

            subject_avg = pd.DataFrame({
                "Subject": ["English", "Computer", "Math"],
                "Average Marks": [
                    df["english"].mean(),
                    df["computer"].mean(),
                    df["math"].mean()
                ]
            })

            fig = px.bar(
                subject_avg,
                x="Subject",
                y="Average Marks",
                text_auto=".1f",
                color_discrete_sequence=["#542B3A"]
            )

            fig.update_layout(yaxis_range=[0, 100])
            fig = style_chart(fig)

            st.plotly_chart(fig, use_container_width=True)

        with right:
            st.subheader("Pass and Fail Distribution")

            result_counts = df["result"].value_counts().reset_index()
            result_counts.columns = ["Result", "Students"]

            fig = px.pie(
                result_counts,
                names="Result",
                values="Students",
                hole=0.55,
                color="Result",
                color_discrete_map={
                    "Pass": "#34495E",
                    "Fail": "#8A4B20"
                }
            )

            fig.update_layout(
                paper_bgcolor="#FFFFFF",
                font=dict(color="#252525", size=14)
            )

            st.plotly_chart(fig, use_container_width=True)

        st.markdown(
            '<div class="section-title">Recent Student Records</div>',
            unsafe_allow_html=True
        )

        st.dataframe(
            df.tail(8).sort_values(
                "student_id",
                ascending=False
            ),
            use_container_width=True,
            hide_index=True
        )


# ---------- STUDENT DIRECTORY ----------

elif page == "Student Directory":

    page_header(
        "Student Directory",
        "Browse, search, filter and manage academic records."
    )

    if df.empty:
        show_empty_message()

    else:
        search = st.text_input("Search by student name or ID")

        filtered = df.copy()

        if search:
            filtered = filtered[
                filtered["name"].astype(str).str.contains(
                    search,
                    case=False,
                    na=False
                ) |
                filtered["student_id"].astype(str).str.contains(
                    search,
                    na=False
                )
            ]

        result_filter = st.selectbox(
            "Filter by result",
            ["All", "Pass", "Fail"]
        )

        if result_filter != "All":
            filtered = filtered[
                filtered["result"] == result_filter
            ]

        st.caption(f"{len(filtered)} student record(s) found.")

        st.dataframe(
            filtered,
            use_container_width=True,
            hide_index=True
        )

        if not filtered.empty:
            st.markdown("### Delete a Student Record")

            selected_id = st.selectbox(
                "Select student ID",
                filtered["student_id"].tolist()
            )

            if st.button("Delete Selected Student"):
                updated = df[df["student_id"] != selected_id]
                save_data(updated)
                st.success("Student record deleted.")
                st.rerun()


# ---------- ADD STUDENT ----------

elif page == "Add Student":

    page_header(
        "Add Student",
        "Enter a new student's information and examination marks."
    )

    # Reset fields only after a successful save.
    # Duplicate-name errors leave the entered values untouched.
    if st.session_state.get("reset_add_student_form", False):
        st.session_state["add_student_name"] = ""
        st.session_state["add_student_english"] = 0
        st.session_state["add_student_computer"] = 0
        st.session_state["add_student_math"] = 0
        st.session_state["reset_add_student_form"] = False

    # Show the success message once after the form has been cleared.
    if st.session_state.get("student_added_message"):
        st.success(st.session_state.pop("student_added_message"))

    with st.form("add_student_form"):

        name = st.text_input(
            "Student Name",
            key="add_student_name"
        )

        st.markdown("#### Subject Marks")

        c1, c2, c3 = st.columns(3)

        with c1:
            english = st.number_input(
                "English",
                min_value=0,
                max_value=100,
                value=0,
                key="add_student_english"
            )

        with c2:
            computer = st.number_input(
                "Computer",
                min_value=0,
                max_value=100,
                value=0,
                key="add_student_computer"
            )

        with c3:
            math = st.number_input(
                "Math",
                min_value=0,
                max_value=100,
                value=0,
                key="add_student_math"
            )

        submitted = st.form_submit_button("Save Student Record")

    if submitted:

        if not name.strip():
            st.error("Please enter the student's name.")

        else:
            current = load_data()

            # Keep duplicate-name checking (case-insensitive).
            duplicate_exists = (
                not current.empty and
                current["name"].astype(str).str.strip().str.casefold().eq(
                    name.strip().casefold()
                ).any()
            )

            if duplicate_exists:
                st.error("A student with this name already exists.")

            else:
                new_student = create_student(
                    name.strip(),
                    english,
                    computer,
                    math
                )

                current = pd.concat(
                    [current, pd.DataFrame([new_student])],
                    ignore_index=True
                )

                save_data(current)

                # Save a message and request a clean form on the next run.
                st.session_state["student_added_message"] = (
                    f"Student record successfully added for "
                    f"{name.strip()}! Grade: {new_student['grade']}."
                )
                st.session_state["reset_add_student_form"] = True

                # This reruns the page, not the whole project or browser.
                st.rerun()


# ---------- INDIVIDUAL REPORT ----------

elif page == "Individual Report":

    page_header(
        "Individual Student Report",
        "Review the academic performance of an individual student."
    )

    if df.empty:
        show_empty_message()

    else:
        # Use student ID as the selection value so repeated names
        # can still be distinguished.
        student_options = df[["student_id", "name"]].copy()
        student_options["choice"] = student_options.apply(
            lambda row: (
                f'{row["name"]} (ID: {int(row["student_id"])})'
            ),
            axis=1
        )

        selected_choice = st.selectbox(
            "Select Student",
            student_options["choice"].tolist()
        )

        selected_id = student_options.loc[
            student_options["choice"] == selected_choice,
            "student_id"
        ].iloc[0]

        student = df[df["student_id"] == selected_id].iloc[0]

        st.markdown(f"### {student['name']}")

        a, b, c = st.columns(3)

        with a:
            metric_card("TOTAL MARKS", f"{student['total']}/300")

        with b:
            metric_card("PERCENTAGE", f"{student['percentage']:.2f}%")

        with c:
            metric_card("GRADE", student["grade"])

        st.markdown("### Subject Performance")

        marks = pd.DataFrame({
            "Subject": ["English", "Computer", "Math"],
            "Marks": [
                student["english"],
                student["computer"],
                student["math"]
            ]
        })

        fig = px.bar(
            marks,
            x="Subject",
            y="Marks",
            text_auto=True,
            color_discrete_sequence=["#34495E"]
        )

        fig.update_layout(yaxis_range=[0, 100])
        fig = style_chart(fig)

        st.plotly_chart(fig, use_container_width=True)

        st.write("**Final Result:**", student["result"])


# ---------- SUBJECT ANALYSIS ----------

elif page == "Subject Analysis":

    page_header(
        "Subject Analysis",
        "Compare classroom performance across the three subjects."
    )

    if df.empty:
        show_empty_message()

    else:
        subjects = ["english", "computer", "math"]

        analysis = pd.DataFrame({
            "Subject": ["English", "Computer", "Math"],
            "Average": [df[s].mean() for s in subjects],
            "Highest": [df[s].max() for s in subjects],
            "Lowest": [df[s].min() for s in subjects]
        })

        st.dataframe(
            analysis.round(2),
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            analysis,
            x="Subject",
            y=["Average", "Highest", "Lowest"],
            barmode="group",
            color_discrete_sequence=[
                "#542B3A",
                "#34495E",
                "#8A4B20"
            ]
        )

        fig.update_layout(yaxis_range=[0, 100])
        fig = style_chart(fig)

        st.plotly_chart(fig, use_container_width=True)


# ---------- GRADE DISTRIBUTION ----------

elif page == "Grade Distribution":

    page_header(
        "Grade Distribution",
        "Understand how grades are distributed across the class."
    )

    if df.empty:
        show_empty_message()

    else:
        order = ["A", "B", "C", "D", "F"]

        counts = (
            df["grade"].value_counts()
            .reindex(order, fill_value=0)
            .rename_axis("Grade")
            .reset_index(name="Students")
        )

        fig = px.bar(
            counts,
            x="Grade",
            y="Students",
            text_auto=True,
            color_discrete_sequence=["#542B3A"]
        )

        fig = style_chart(fig)

        st.plotly_chart(fig, use_container_width=True)

        st.dataframe(
            counts,
            use_container_width=True,
            hide_index=True
        )


# ---------- REPORTS AND EXPORTS ----------

elif page == "Reports & Exports":

    page_header(
        "Reports and Exports",
        "Download student records and classroom performance reports."
    )

    if df.empty:
        show_empty_message()

    else:
        st.markdown("### CSV Export")

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download Student Records (CSV)",
            data=csv_data,
            file_name="student_records.csv",
            mime="text/csv"
        )

        st.markdown("### Excel Report")

        if st.button("Prepare Excel Report"):
            report_file = export_excel(df)

            with open(report_file, "rb") as file:
                st.download_button(
                    "Download Excel Report",
                    data=file.read(),
                    file_name="performance_report.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
