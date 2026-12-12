# 🤖 AI-Powered Meeting Intelligence System

## 📌 Project Overview

The AI-Powered Meeting Intelligence System is a Generative AI application that automatically analyzes meeting transcripts and converts conversations into structured and actionable business information.

It uses Python, LangChain, Groq LLM and Streamlit to understand meeting discussions, extract action items, identify responsible employees, resolve deadlines and generate consolidated meeting reports.

The main objective is to reduce manual meeting analysis and help teams track responsibilities, decisions, deadlines and potential risks efficiently.

## 🚀 Technologies Used

- Python
- LangChain
- Groq LLM API
- Pydantic
- Streamlit
- Pandas
- JSON
- Dateparser

## ✨ Key Features

- **Meeting Summarization:** Generates meaningful summaries of meeting discussions.
- **Action Item Extraction:** Identifies tasks, responsible employees and supporting evidence.
- **Employee Mapping:** Retrieves employee names, email addresses and roles from the employee directory.
- **Deadline Resolution:** Converts relative deadlines into actual calendar dates.
- **Priority Classification:** Classifies tasks into High, Medium and Low priority.
- **Urgency Classification:** Classifies tasks into Critical, High, Medium and Low urgency.
- **Decision Extraction:** Identifies important decisions made during meetings.
- **Risk Identification:** Detects potential project and operational risks.
- **Dependency Identification:** Identifies dependencies between tasks and activities.
- **Open Questions:** Extracts unresolved questions from meeting discussions.
- **Report Generation:** Generates consolidated JSON and human-readable reports.

## 📂 Project Structure

```text
AI-Powered-Meeting-Intelligence-System/
│
├── data/
│   ├── incident_review.txt
│   ├── product_sync.txt
│   ├── sprint_planning.txt
│   └── people.json
│
├── app.py
├── meeting_intelligence.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the Project Folder

```bash
cd AI-Powered-Meeting-Intelligence-System
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### 4. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 5. Configure Groq API Key

Create a `.env` file in the project directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Get your API key from:

https://console.groq.com/keys

**Note:** Never upload your actual `.env` file or API key to GitHub.

## ▶️ Run the Application

Start the Streamlit application using:

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔄 Project Workflow

```mermaid
flowchart TD
    A[Meeting Transcripts] --> B[Meeting Analysis]
    B --> C[Action Item Extraction]
    C --> D[Employee Mapping]
    D --> E[Deadline Resolution]
    E --> F[Priority Classification]
    F --> G[Meeting Intelligence Extraction]
    G --> H[Report Generation]
    H --> I[Consolidated JSON]
    H --> J[Human Readable Report]
    I --> K[Streamlit Dashboard]
    J --> K
```

## 📥 Input Files

The application uses four input files:

| File | Description |
|---|---|
| incident_review.txt | Payment failure incident discussion |
| product_sync.txt | CSV export feature discussion |
| sprint_planning.txt | Onboarding improvement discussion |
| people.json | Employee names, roles and email addresses |

## 📊 Application Sections

The Streamlit application contains three main sections:

### 1. Input
- Upload meeting transcript files.
- Upload employee directory.
- Select reference date.
- Process meetings.

### 2. Results

Three tabs display the extracted information:

- Meeting Summary
- Action Items
- Decisions & Risks

### 3. Download Results

Users can download:

- Consolidated JSON output
- Human-readable meeting report

## 📄 Expected Outputs

The application generates:

1. Structured JSON containing meeting summaries, action items, employee details, deadlines, decisions, risks, dependencies and open questions.
2. Human-readable consolidated meeting report.

## 🧠 LangChain Concepts Used

- `init_chat_model` – Initializes the Groq language model.
- `ChatPromptTemplate` – Creates reusable prompts.
- `Pydantic` – Defines structured output schemas.
- `PydanticOutputParser` – Validates structured LLM responses.
- `model.invoke()` – Executes model requests.

## 🎯 Project Objective

The goal of this project is to transform unstructured meeting conversations into meaningful, structured and actionable information using Generative AI.

It helps teams understand meeting outcomes, track responsibilities, manage deadlines and identify potential risks efficiently.

---

**Developed using Python, LangChain, Groq LLM and Streamlit.**
