import streamlit as st
import requests
import json

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Agentic AI Orchestrator",
    page_icon="🤖",
    layout="wide"
)

# ---------------- CUSTOM CSS ----------------
st.markdown("""
<style>

.main {
    background-color: #0E1117;
}

.title {
    text-align: center;
    font-size: 42px;
    font-weight: 700;
    color: white;
    margin-bottom: 0;
}

.subtitle {
    text-align: center;
    color: #8B949E;
    margin-bottom: 30px;
    font-size: 18px;
}

.stTextArea textarea {
    background-color: #161B22 !important;
    color: white !important;
    border-radius: 12px !important;
    border: 1px solid #30363D !important;
    padding: 15px !important;
}

.status-card {
    background: #161B22;
    border-left: 4px solid #3B82F6;
    padding: 14px;
    border-radius: 10px;
    margin-bottom: 10px;
    color: white;
    font-size: 15px;
}

.output-card {
    background: #161B22;
    border: 1px solid #30363D;
    border-radius: 15px;
    padding: 25px;
    color: white;
    font-size: 16px;
    line-height: 1.8;
    margin-top: 10px;
}

.block-container {
    padding-top: 2rem;
}

div.stButton > button {
    width: 100%;
    background-color: #2563EB;
    color: white;
    border-radius: 12px;
    height: 50px;
    border: none;
    font-size: 18px;
    font-weight: 600;
}

div.stButton > button:hover {
    background-color: #1D4ED8;
    color: white;
}

</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown(
    '<div class="title">🤖 Agentic AI Multi-Step Task Orchestrator</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Planner → Retriever → Analyzer → Writer</div>',
    unsafe_allow_html=True
)

# ---------------- INPUT ----------------
query = st.text_area(
    "Enter Query",
    placeholder="Example: Compare Python vs Java for backend development",
    height=180
)

# ---------------- BUTTON ----------------
if st.button("🚀 Execute Pipeline"):

    if not query.strip():
        st.warning("Please enter a query.")
    else:

        status_placeholder = st.empty()

        try:
            response = requests.post(
                "http://127.0.0.1:8000/orchestrate",
                json={"query": query},
                stream=True
            )

            statuses = []
            final_answer = ""

            for line in response.iter_lines():
                if line:
                    decoded = line.decode("utf-8")

                    try:
                        data = json.loads(decoded)

                        event_type = data.get("type")
                        message = data.get("message", "")

                        if event_type == "status":
                            statuses.append(message)

                            html = ""

                            for status in statuses:
                                html += f"""
                                <div class="status-card">
                                    ⚡ {status}
                                </div>
                                """

                            status_placeholder.markdown(
                                html,
                                unsafe_allow_html=True
                            )

                        elif event_type == "final":
                            final_answer = data.get("answer", "")

                    except:
                        pass

            st.markdown("### 📝 Final Response")

            st.markdown(
                f"""
                <div class="output-card">
                    {final_answer}
                </div>
                """,
                unsafe_allow_html=True
            )

        except Exception as e:
            st.error(f"Error: {e}")