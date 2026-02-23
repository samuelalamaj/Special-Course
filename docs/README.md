# 📊 OLAP Business Intelligence Assistant

A natural language Business Intelligence application that allows users to perform OLAP (Online Analytical Processing) operations on a Global Retail Sales dataset through conversation.

Built with Streamlit, Pandas, Plotly, and Groq (Llama 3.3 70B).

---

## Features

- **Natural Language Queries** — Ask business questions in plain English
- **5 OLAP Operations** — Slice, Dice, Group & Summarize, Drill-Down, Compare
- **Auto-Generated Code** — Transparent pandas code for every query
- **Interactive Charts** — Plotly visualizations rendered inline
- **Chat History** — Maintains conversation context for follow-up questions
- **Example Prompts** — Clickable example queries organized by OLAP operation
- **Dataset Overview** — Key metrics displayed in the sidebar

---

## Dataset

| Attribute   | Value                                              |
| ----------- | -------------------------------------------------- |
| Records     | 10,000 transactions                                |
| Time Period | January 2022 – December 2024                       |
| Regions     | North America, Europe, Asia Pacific, Latin America |
| Categories  | Electronics, Furniture, Office Supplies, Clothing  |
| Segments    | Consumer, Corporate, Home Office                   |

---

## Setup Instructions

### Prerequisites

- Python 3.9 or higher
- A Groq API key (free at [console.groq.com](https://console.groq.com))

### Step 1: Clone the Repository

```bash
git clone https://github.com/your-username/olap-streamlit-app.git
cd olap-streamlit-app
```

### Step 2: Create Virtual Environment

```bash
python -m venv venv
```

Activate it:

- **Windows:** `venv\Scripts\activate`
- **Mac/Linux:** `source venv/bin/activate`

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure API Key

Create the file `.streamlit/secrets.toml` and add:

```toml
GROQ_API_KEY = "your-groq-api-key-here"
```

### Step 5: Generate Dataset (if not included)

```bash
python generate_dataset.py
```

### Step 6: Run the Application

```bash
python -m streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`.

---

## Project Structure

```
olap-streamlit-app/
├── app.py                  # Main Streamlit application
├── prompts.py              # System prompt and LLM templates
├── data_utils.py           # Data loading, caching, helpers
├── generate_dataset.py     # Dataset generation script
├── requirements.txt        # Python dependencies
├── .gitignore              # Git ignore rules
├── .streamlit/
│   └── secrets.toml        # API key (not committed)
├── data/
│   └── global_retail_sales.csv
├── docs/
│   ├── README.md           # This file
│   └── prompt_design.md    # Prompt engineering documentation
└── screenshots/            # App screenshots for documentation
```

---

## Example Queries

| OLAP Operation        | Example Query                                  |
| --------------------- | ---------------------------------------------- |
| **Slice**             | "Show only sales from 2024"                    |
| **Dice**              | "Show Electronics sales in Europe"             |
| **Group & Summarize** | "What is the total revenue by region?"         |
| **Drill-Down**        | "Break down 2024 revenue by quarter"           |
| **Compare**           | "Compare 2023 vs 2024 total revenue by region" |

---

## Technical Stack

| Component       | Technology                 |
| --------------- | -------------------------- |
| Frontend        | Streamlit                  |
| Data Processing | Pandas                     |
| LLM             | Llama 3.3 70B via Groq API |
| Visualization   | Plotly                     |

---

## Author

Built as a Tier 2 (Builder) capstone project for the Business Intelligence OLAP Assistant course.
