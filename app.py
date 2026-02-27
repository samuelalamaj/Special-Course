import streamlit as st
import pandas as pd
import plotly.express as px
import re
import time
from groq import Groq

from data_utils import load_data, get_dataset_overview, get_sample_rows, get_column_info
from prompts import SYSTEM_PROMPT, EXAMPLE_PROMPTS, build_messages

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="OLAP Business Intelligence Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================
# MINIMAL CSS STYLING (design only, no functionality changes)
# ============================================================

st.markdown("""
<style>
    /* Clean background gradient */
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    /* Hide default Streamlit branding */
    #MainMenu, footer, header { visibility: hidden; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.97) !important;
        box-shadow: 4px 0 20px rgba(0,0,0,0.08) !important;
    }

    /* Sidebar metric cards */
    section[data-testid="stSidebar"] [data-testid="stMetric"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        border-radius: 12px !important;
        padding: 0.8rem !important;
        box-shadow: 0 4px 12px rgba(102,126,234,0.25) !important;
    }

    section[data-testid="stSidebar"] [data-testid="stMetric"] label {
        color: rgba(255,255,255,0.85) !important;
    }

    section[data-testid="stSidebar"] [data-testid="stMetric"] [data-testid="stMetricValue"] {
        color: white !important;
        font-weight: 700 !important;
    }

    /* Chat messages */
    [data-testid="stChatMessage"] {
        background: rgba(255,255,255,0.95) !important;
        border-radius: 16px !important;
        padding: 1.25rem !important;
        margin-bottom: 0.75rem !important;
        box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
        border: 1px solid #e2e8f0 !important;
    }

    /* Main title area — white text on gradient background */
    .main > .block-container > div:first-child h1 {
        color: white !important;
    }

    .main > .block-container > div:first-child p {
        color: rgba(255,255,255,0.85) !important;
    }

    /* OLAP operation info badge */
    div[data-testid="stAlertContentInfo"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 10px !important;
    }

    div[data-testid="stAlertContentInfo"] p {
        color: white !important;
    }

    /* Rounded dataframes and charts */
    [data-testid="stDataFrame"] {
        border-radius: 10px !important;
        overflow: hidden !important;
    }

    .stPlotlyChart {
        border-radius: 10px !important;
        overflow: hidden !important;
    }

    /* Sidebar buttons */
    section[data-testid="stSidebar"] .stButton > button {
        border-radius: 8px !important;
        transition: all 0.2s ease !important;
    }

    section[data-testid="stSidebar"] .stButton > button:hover {
        border-color: #667eea !important;
        color: #667eea !important;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================
# LOAD DATA
# ============================================================

df = load_data()

# ============================================================
# CONFIGURE GROQ API
# ============================================================

client = Groq(api_key=st.secrets["GROQ_API_KEY"])
MODEL_NAME = "llama-3.3-70b-versatile"

# ============================================================
# SESSION STATE (for chat history)
# ============================================================

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "messages" not in st.session_state:
    st.session_state.messages = []

# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:
    st.title("📊 OLAP Assistant")
    st.markdown("---")

    # Dataset overview
    st.subheader("📋 Dataset Overview")
    overview = get_dataset_overview(df)
    for key, value in overview.items():
        st.metric(label=key, value=value)

    st.markdown("---")

    # Example prompts by OLAP operation
    st.subheader("💡 Example Queries")
    for operation, prompts in EXAMPLE_PROMPTS.items():
        with st.expander(f"**{operation}**"):
            for prompt in prompts:
                if st.button(prompt, key=f"btn_{hash(prompt)}_{operation}"):
                    st.session_state.selected_prompt = prompt

    st.markdown("---")

    # Show raw data toggle
    if st.checkbox("Show Raw Data Sample"):
        st.dataframe(get_sample_rows(df, 10), use_container_width=True)

    if st.checkbox("Show Column Info"):
        st.dataframe(get_column_info(df), use_container_width=True)

    # Clear chat button
    st.markdown("---")
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.session_state.messages = []
        st.rerun()

# ============================================================
# MAIN AREA
# ============================================================

st.title("📊 Business Intelligence OLAP Assistant")
st.markdown("Ask questions about the **Global Retail Sales** dataset using natural language.")
st.markdown("*Supports: Slice, Dice, Group & Summarize, Drill-Down, Compare*")
st.markdown("---")

# ============================================================
# HELPER: Parse the LLM response into sections
# ============================================================

def parse_response(response_text):
    """Parse the LLM response into structured sections."""
    sections = {
        "olap_operation": "",
        "code": "",
        "explanation": "",
        "followup": ""
    }

    # Extract OLAP Operation
    olap_match = re.search(r"### OLAP Operation\s*\n(.*?)(?=###|\Z)", response_text, re.DOTALL)
    if olap_match:
        sections["olap_operation"] = olap_match.group(1).strip()

    # Extract Code block
    code_match = re.search(r"```python\s*\n(.*?)```", response_text, re.DOTALL)
    if code_match:
        sections["code"] = code_match.group(1).strip()

    # Extract Explanation
    explanation_match = re.search(r"### Explanation\s*\n(.*?)(?=###|\Z)", response_text, re.DOTALL)
    if explanation_match:
        sections["explanation"] = explanation_match.group(1).strip()

    # Extract Follow-up Questions
    followup_match = re.search(r"### Follow-up Questions\s*\n(.*?)(?=###|\Z)", response_text, re.DOTALL)
    if followup_match:
        sections["followup"] = followup_match.group(1).strip()

    return sections


# ============================================================
# HELPER: Safely execute pandas code
# ============================================================

def execute_code(code, dataframe):
    """Execute the generated pandas code safely and return results."""
    try:
        # Remove any accidental imports or pd.read_csv
        code = re.sub(r"df\s*=\s*pd\.read_csv\(.+?\)", "# df already loaded", code)
        code = re.sub(r"^import .+$", "", code, flags=re.MULTILINE)
        code = re.sub(r"^from .+$", "", code, flags=re.MULTILINE)

        # Create a safe execution environment
        exec_globals = {
            "df": dataframe.copy(),
            "pd": pd,
            "px": px,
        }
        exec_locals = {}

        # Execute the code
        exec(code, exec_globals, exec_locals)

        # Get results
        result = exec_locals.get("result", None)
        fig = exec_locals.get("fig", None)

        return result, fig, None

    except Exception as e:
        return None, None, str(e)


# ============================================================
# HELPER: Call the Groq API with retry
# ============================================================

def ask_llm(user_question):
    """Send the user question to Groq with automatic retry."""
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for msg in st.session_state.chat_history:
        messages.append({
            "role": msg["role"],
            "content": msg["content"]
        })

    messages.append({
        "role": "user",
        "content": user_question
    })

    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.1,
                max_tokens=4096,
            )
            return response.choices[0].message.content, None

        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(2)
            else:
                return None, f"Unable to connect after {max_retries} attempts. Please try again in a moment. (Error: {str(e)})"


# ============================================================
# DISPLAY CHAT HISTORY
# ============================================================

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "user":
            st.markdown(msg["content"])
        else:
            # Display structured assistant response
            if "sections" in msg:
                sections = msg["sections"]

                # OLAP Operation badge
                if sections.get("olap_operation"):
                    st.info(f"🔍 **OLAP Operation:** {sections['olap_operation']}")

                # Code in expander
                if sections.get("code"):
                    with st.expander("📝 View Generated Code"):
                        st.code(sections["code"], language="python")

                # Results table
                if msg.get("result") is not None:
                    st.subheader("📊 Results")
                    if isinstance(msg["result"], pd.DataFrame):
                        st.dataframe(msg["result"], use_container_width=True)
                    elif isinstance(msg["result"], pd.Series):
                        st.dataframe(msg["result"].reset_index(), use_container_width=True)
                    else:
                        st.write(msg["result"])

                # Chart
                if msg.get("fig") is not None:
                    st.plotly_chart(msg["fig"], use_container_width=True)

                # Explanation
                if sections.get("explanation"):
                    st.subheader("💡 Analysis")
                    st.markdown(sections["explanation"])

                # Follow-up questions
                if sections.get("followup"):
                    st.subheader("🔮 Suggested Follow-ups")
                    st.markdown(sections["followup"])

                # Error if any
                if msg.get("error"):
                    st.error(f"⚠️ Code execution error: {msg['error']}")
            else:
                st.markdown(msg["content"])


# ============================================================
# CHAT INPUT
# ============================================================

# Check if a prompt was selected from the sidebar
user_input = None
if "selected_prompt" in st.session_state:
    user_input = st.session_state.selected_prompt
    del st.session_state.selected_prompt

# Chat input box
if prompt := st.chat_input("Ask a question about the sales data..."):
    user_input = prompt

# Process user input
if user_input:
    # Display user message
    with st.chat_message("user"):
        st.markdown(user_input)

    # Add to display history
    st.session_state.messages.append({"role": "user", "content": user_input})

    # Call the LLM
    with st.chat_message("assistant"):
        with st.spinner("Analyzing your question..."):
            response_text, error = ask_llm(user_input)

        if error:
            st.error(f"❌ API Error: {error}")
            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Error: {error}"
            })
        else:
            # Parse the response
            sections = parse_response(response_text)

            # Display OLAP Operation
            if sections["olap_operation"]:
                st.info(f"🔍 **OLAP Operation:** {sections['olap_operation']}")

            # Execute the code
            result = None
            fig = None
            exec_error = None

            if sections["code"]:
                # Show code in expander
                with st.expander("📝 View Generated Code"):
                    st.code(sections["code"], language="python")

                # Execute it
                result, fig, exec_error = execute_code(sections["code"], df)

                # Display results
                if result is not None:
                    st.subheader("📊 Results")
                    if isinstance(result, pd.DataFrame):
                        st.dataframe(result, use_container_width=True)
                    elif isinstance(result, pd.Series):
                        st.dataframe(result.reset_index(), use_container_width=True)
                    else:
                        st.write(result)

                # Display chart
                if fig is not None:
                    st.plotly_chart(fig, use_container_width=True)

                # Display execution error
                if exec_error:
                    st.error(f"⚠️ Code execution error: {exec_error}")

            # Display explanation
            if sections["explanation"]:
                st.subheader("💡 Analysis")
                st.markdown(sections["explanation"])

            # Display follow-up questions
            if sections["followup"]:
                st.subheader("🔮 Suggested Follow-ups")
                st.markdown(sections["followup"])

            # Save to chat history (for Groq context)
            st.session_state.chat_history.append({
                "role": "user",
                "content": user_input
            })
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": response_text
            })

            # Save to display history (for rendering)
            stored_result = None
            if result is not None:
                if isinstance(result, (pd.DataFrame, pd.Series)):
                    stored_result = result.copy()
                else:
                    stored_result = result

            st.session_state.messages.append({
                "role": "assistant",
                "sections": sections,
                "result": stored_result,
                "fig": fig,
                "error": exec_error
            })
