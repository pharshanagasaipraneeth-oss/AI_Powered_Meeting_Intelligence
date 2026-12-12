
import streamlit as st
import json
from datetime import datetime
from meeting_intelligence import process_transcripts

st.set_page_config(
    page_title="AI Meeting Intelligence",
    page_icon="📊",
    layout="wide"
)

st.title("AI-Powered Meeting Intelligence System")

st.write(
    "Convert meeting transcripts into structured "
    "summaries, action items and reports."
)

st.divider()

# SECTION 1: INPUT
st.header("1. Input")

meeting_files = st.file_uploader(
    "Upload Meeting Transcripts",
    type=["txt"],
    accept_multiple_files=True
)

people_file = st.file_uploader(
    "Upload Employee Directory (people.json)",
    type=["json"]
)

reference_date = st.date_input(
    "Select Reference Date",
    value=datetime.today().date()
)

process_button = st.button(
    "Process Meetings",
    type="primary"
)

if process_button:

    if not meeting_files or not people_file:
        st.error("Please upload transcripts and people.json.")

    else:
        try:
            transcripts = {}

            for uploaded_file in meeting_files:
                transcripts[uploaded_file.name] = (
                    uploaded_file.getvalue().decode("utf-8")
                )

            employees = json.loads(
                people_file.getvalue().decode("utf-8")
            )

            expected_files = {
                "incident_review.txt",
                "product_sync.txt",
                "sprint_planning.txt"
            }

            if set(transcripts.keys()) != expected_files:
                st.error(
                    "Please upload all three required meeting files."
                )
                st.stop()

            with st.spinner("Analyzing all meetings..."):

                results, json_output, report_output = (
                    process_transcripts(
                        transcripts,
                        employees,
                        datetime.combine(
                            reference_date,
                            datetime.min.time()
                        )
                    )
                )

            st.session_state["results"] = results
            st.session_state["json_output"] = json_output
            st.session_state["report_output"] = report_output

            st.success("All meetings processed successfully!")

        except Exception as e:
            st.error(f"Processing failed: {e}")


# SECTION 2: RESULTS
if "results" in st.session_state:

    st.header("2. Results")

    results = st.session_state["results"]

    tab1, tab2, tab3 = st.tabs([
        "Meeting Summary",
        "Action Items",
        "Decisions & Risks"
    ])

    with tab1:
        for name, meeting in results.items():

            with st.expander(name, expanded=True):

                st.subheader("Summary")
                st.write(meeting["summary"])

                st.subheader("Participants")
                st.write(meeting["participants"])

                st.subheader("Main Topics")
                st.write(meeting["main_topics"])

                st.subheader("Discussion Points")
                st.write(meeting["discussion_points"])

    with tab2:

        all_tasks = []

        for name, meeting in results.items():

            for task in meeting["action_items"]:

                employee = task.get("employee_details", {})
                deadline = task.get("deadline_details", {})

                all_tasks.append({
                    "Meeting": name,
                    "Task": task["task"],
                    "Owner": employee.get("employee_name"),
                    "Email": employee.get("email"),
                    "Role": employee.get("role"),
                    "Original Deadline": task.get(
                        "original_deadline"
                    ),
                    "Resolved Deadline": deadline.get(
                        "resolved_deadline"
                    ),
                    "Priority": task["priority"],
                    "Urgency": task["urgency"],
                    "Assignment": task["assignment_status"],
                    "Timestamp": task.get("timestamp"),
                    "Evidence": task["evidence"],
                    "Review Required": task.get(
                        "review_required", False
                    )
                })

        st.dataframe(
            all_tasks,
            use_container_width=True,
            hide_index=True
        )

    with tab3:

        for name, meeting in results.items():

            with st.expander(name):

                for section in [
                    "decisions",
                    "risks",
                    "dependencies",
                    "open_questions"
                ]:

                    st.subheader(section.replace("_", " ").title())

                    for item in meeting[section]:
                        st.write("- " + item)


# SECTION 3: DOWNLOAD RESULTS
if "json_output" in st.session_state:

    st.divider()

    st.header("3. Download Results")

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "Download Consolidated JSON",
            data=st.session_state["json_output"],
            file_name="consolidated_meeting_report.json",
            mime="application/json"
        )

    with col2:
        st.download_button(
            "Download Meeting Report",
            data=st.session_state["report_output"],
            file_name="meeting_report.md",
            mime="text/markdown"
        )
