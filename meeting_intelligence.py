
import os
import json
import re
from datetime import datetime, timedelta
from typing import List, Optional

import dateparser
from dotenv import load_dotenv

from pydantic import BaseModel, Field
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser


# =====================================================
# 1. LOAD ENVIRONMENT VARIABLES
# =====================================================

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

if not GROQ_API_KEY:
    raise ValueError(
        "GROQ_API_KEY not found. Please add it to your .env file."
    )


# =====================================================
# 2. INITIALIZE GROQ MODEL
# =====================================================

model = init_chat_model(
    "openai/gpt-oss-120b",
    model_provider="groq",
    temperature=0
)

print("Groq model initialized successfully!")


# =====================================================
# 3. PYDANTIC OUTPUT SCHEMAS
# =====================================================

class ActionItem(BaseModel):

    task: str

    owner: Optional[str] = None

    original_deadline: Optional[str] = None

    timestamp: Optional[str] = None

    evidence: str

    assignment_status: str = Field(
        description="Confirmed, Tentative or Unassigned"
    )

    priority: str

    priority_reason: str

    urgency: str

    urgency_reason: str


class MeetingAnalysis(BaseModel):

    meeting_name: str

    participants: List[str]

    summary: str

    main_topics: List[str]

    discussion_points: List[str]

    action_items: List[ActionItem]

    decisions: List[str]

    risks: List[str]

    dependencies: List[str]

    open_questions: List[str]


# =====================================================
# 4. CREATE OUTPUT PARSER
# =====================================================

parser = PydanticOutputParser(
    pydantic_object=MeetingAnalysis
)


# =====================================================
# 5. CREATE LANGCHAIN PROMPT
# =====================================================

prompt = ChatPromptTemplate.from_messages([

    (
        "system",
        """
        You are an expert AI Meeting Intelligence Assistant.

        Analyze the meeting transcript carefully.

        Your responsibilities:

        1. Generate a meaningful meeting summary.
        2. Identify meeting participants.
        3. Identify main topics and discussion points.
        4. Extract genuine action items.
        5. Identify responsible employees.
        6. Extract original deadline expressions.
        7. Preserve meeting timestamps.
        8. Provide supporting evidence.
        9. Identify assignment status:
           Confirmed, Tentative or Unassigned.
        10. Classify priority as High, Medium or Low.
        11. Classify urgency as Critical, High, Medium or Low.
        12. Identify important decisions.
        13. Identify potential risks.
        14. Identify dependencies.
        15. Identify unresolved questions.

        Important rules:

        - Never invent employee names.
        - Never invent email addresses.
        - Never invent deadlines.
        - Do not treat every suggestion as an action item.
        - Missing owners must be marked Unassigned.
        - Tentative assignments must remain Tentative.
        - Preserve original deadline expressions.
        - Include evidence from the transcript.
        - Keep decisions separate from action items.
        - Flag uncertainty instead of guessing.

        Priority and urgency must be classified separately.

        {format_instructions}
        """
    ),

    (
        "human",
        """
        Analyze this meeting transcript:

        {transcript}
        """
    )

])


# =====================================================
# 6. MEETING ANALYSIS FUNCTION
# =====================================================

def analyze_meeting(transcript):

    messages = prompt.format_messages(

        transcript=transcript,

        format_instructions=parser.get_format_instructions()

    )

    response = model.invoke(messages)

    result = parser.parse(response.content)

    return result


# =====================================================
# 7. PROCESS ALL MEETINGS
# =====================================================

def process_all_meetings(meetings):

    all_results = {}

    for filename, transcript in meetings.items():

        print(f"\nProcessing: {filename}")

        result = analyze_meeting(transcript)

        all_results[filename] = result.model_dump()

        print(f"Completed: {filename}")

    return all_results


# =====================================================
# 8. EMPLOYEE MAPPING
# =====================================================

def map_employee(employee_name, employees):

    if not employee_name:

        return {
            "employee_name": None,
            "email": None,
            "role": None,
            "review_required": True
        }

    # Support both list and dictionary JSON structures

    employee_list = (
        employees.get("employees", [])
        if isinstance(employees, dict)
        else employees
    )

    if not isinstance(employee_list, list):
        employee_list = []

    employee_name = employee_name.strip().lower()

    # First try exact full-name matching

    matches = [

        employee for employee in employee_list

        if employee.get("name", "").strip().lower()
        == employee_name

    ]

    # If no exact match, try first-name matching

    if not matches:

        matches = [

            employee for employee in employee_list

            if employee.get("name", "").strip().lower().split()[0]
            == employee_name

        ]

    # Accept only one unambiguous match

    if len(matches) == 1:

        employee = matches[0]

        return {

            "employee_name": employee["name"],

            "email": employee.get("email"),

            "role": employee.get("role"),

            "review_required": False

        }

    # Do not guess if employee is missing or ambiguous

    return {

        "employee_name": employee_name,

        "email": None,

        "role": None,

        "review_required": True

    }


# =====================================================
# 9. DEADLINE RESOLUTION
# =====================================================

def resolve_deadline(deadline_text, reference_date):

    if not deadline_text:

        return {

            "resolved_deadline": None,

            "deadline_status": "Unspecified"

        }

    text = deadline_text.strip().lower()

    # Today

    if re.search(r"\btoday\b", text):

        return {

            "resolved_deadline":
                reference_date.strftime("%Y-%m-%d"),

            "deadline_status": "Resolved"

        }

    # Tomorrow

    if re.search(r"\btomorrow\b", text):

        date = reference_date + timedelta(days=1)

        return {

            "resolved_deadline":
                date.strftime("%Y-%m-%d"),

            "deadline_status": "Resolved"

        }

    # End of this week

    if "end of this week" in text:

        days = (6 - reference_date.weekday()) % 7

        date = reference_date + timedelta(days=days)

        return {

            "resolved_deadline":
                date.strftime("%Y-%m-%d"),

            "deadline_status": "Resolved"

        }

    # Weekday mapping

    weekdays = {

        "monday": 0,
        "tuesday": 1,
        "wednesday": 2,
        "thursday": 3,
        "friday": 4,
        "saturday": 5,
        "sunday": 6

    }

    weekday_match = re.search(

        r"\b(next\s+)?(monday|tuesday|wednesday|"
        r"thursday|friday|saturday|sunday)\b",

        text

    )

    if weekday_match:

        is_next = weekday_match.group(1) is not None

        weekday = weekdays[weekday_match.group(2)]

        days = (weekday - reference_date.weekday()) % 7

        if days == 0:
            days = 7

        if is_next:
            days += 7

        date = reference_date + timedelta(days=days)

        return {

            "resolved_deadline":
                date.strftime("%Y-%m-%d"),

            "deadline_status": "Resolved"

        }

    # Try parsing explicit calendar dates

    parsed_date = dateparser.parse(

        deadline_text,

        settings={

            "RELATIVE_BASE": reference_date,

            "PREFER_DATES_FROM": "future"

        }

    )

    if parsed_date:

        return {

            "resolved_deadline":
                parsed_date.strftime("%Y-%m-%d"),

            "deadline_status": "Resolved"

        }

    return {

        "resolved_deadline": None,

        "deadline_status": "Requires Review"

    }


# =====================================================
# 10. ENRICH ACTION ITEMS
# =====================================================

def enrich_action_items(
    all_results,
    employees,
    reference_date
):

    for meeting_name, meeting in all_results.items():

        for task in meeting["action_items"]:

            # Employee mapping

            employee_info = map_employee(

                task.get("owner"),

                employees

            )

            # Deadline resolution

            deadline_info = resolve_deadline(

                task.get("original_deadline"),

                reference_date

            )

            # Add employee details

            task["employee_details"] = employee_info

            # Add deadline details

            task["deadline_details"] = deadline_info

            # Review status

            task["review_required"] = (

                employee_info["review_required"]

                or deadline_info["deadline_status"]
                == "Requires Review"

            )

    return all_results


# =====================================================
# 11. GENERATE HUMAN-READABLE REPORT
# =====================================================

def generate_report(all_results):

    report = (
        "# AI-Powered Meeting Intelligence Report\n\n"
    )

    for meeting_name, meeting in all_results.items():

        report += f"\n## {meeting_name}\n\n"

        # Summary

        report += "### Meeting Summary\n\n"

        report += meeting["summary"] + "\n\n"

        # Participants

        report += "### Participants\n\n"

        for participant in meeting["participants"]:

            report += f"- {participant}\n"

        # Topics

        report += "\n### Main Topics\n\n"

        for topic in meeting["main_topics"]:

            report += f"- {topic}\n"

        # Action items

        report += "\n### Action Items\n\n"

        for task in meeting["action_items"]:

            report += f"**Task:** {task['task']}\n\n"

            report += (
                f"- Owner: {task.get('owner')}\n"
            )

            report += (
                f"- Assignment: "
                f"{task['assignment_status']}\n"
            )

            report += (
                f"- Original Deadline: "
                f"{task.get('original_deadline')}\n"
            )

            report += (
                f"- Timestamp: "
                f"{task.get('timestamp')}\n"
            )

            report += (
                f"- Priority: {task['priority']}\n"
            )

            report += (
                f"- Priority Reason: "
                f"{task['priority_reason']}\n"
            )

            report += (
                f"- Urgency: {task['urgency']}\n"
            )

            report += (
                f"- Urgency Reason: "
                f"{task['urgency_reason']}\n"
            )

            report += (
                f"- Evidence: {task['evidence']}\n"
            )

            employee = task.get(
                "employee_details", {}
            )

            report += (
                f"- Employee Email: "
                f"{employee.get('email')}\n"
            )

            report += (
                f"- Employee Role: "
                f"{employee.get('role')}\n"
            )

            deadline = task.get(
                "deadline_details", {}
            )

            report += (
                f"- Resolved Deadline: "
                f"{deadline.get('resolved_deadline')}\n"
            )

            report += (
                f"- Review Required: "
                f"{task.get('review_required')}\n\n"
            )

        # Decisions, risks, dependencies and questions

        sections = [

            "decisions",
            "risks",
            "dependencies",
            "open_questions"

        ]

        for section in sections:

            report += (
                f"\n### {section.replace('_', ' ').title()}\n\n"
            )

            for item in meeting[section]:

                report += f"- {item}\n"

    return report


# =====================================================
# 12. MAIN PROJECT WORKFLOW
# =====================================================

def process_transcripts(
    transcripts,
    employees,
    reference_date
):

    # Step 1: Analyze all meetings

    results = process_all_meetings(transcripts)

    # Step 2: Map employees and resolve deadlines

    results = enrich_action_items(

        results,

        employees,

        reference_date

    )

    # Step 3: Generate JSON output

    json_output = json.dumps(

        results,

        indent=4,

        ensure_ascii=False

    )

    # Step 4: Generate human-readable report

    report_output = generate_report(results)

    return results, json_output, report_output


print("\nMeeting Intelligence System is ready!")
