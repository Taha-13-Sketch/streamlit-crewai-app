# streamlit_app.py
"""Streamlit UI for the CrewAI Research Multi-Agent System.

Accepts a research topic from the user, runs the CrewAI crew,
and displays verbose logs + final result.
"""

import streamlit as st
import sys
import io
import logging
import traceback
from main import create_crew

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(page_title="CrewAI Research Assistant", layout="centered")

st.title("🚀 CrewAI Research Assistant")
st.markdown("Enter a research topic below and click **Run Research**. "
            "The multi‑agent crew will research it and return a summary.")

# ── Input ────────────────────────────────────────────────────────────────────
topic = st.text_input("Research topic", value="Artificial Intelligence",
                       placeholder="e.g. Quantum Computing, Climate Change…")
run_button = st.button("▶️ Run Research")

# ── Execution ────────────────────────────────────────────────────────────────
if run_button:
    if not topic.strip():
        st.error("Please provide a research topic.")
        st.stop()

    status_placeholder = st.empty()
    status_placeholder.info("⏳ Running crew… this may take a minute.")

    # ── Capture both stdout AND logging output ───────────────────────────────
    log_buffer = io.StringIO()

    # 1) Redirect stdout
    original_stdout = sys.stdout
    sys.stdout = log_buffer

    # 2) Attach a StreamHandler to the root logger so we capture CrewAI's
    #    verbose logging output too.
    log_handler = logging.StreamHandler(log_buffer)
    log_handler.setLevel(logging.DEBUG)
    log_handler.setFormatter(logging.Formatter("%(asctime)s [%(name)s] %(message)s"))
    root_logger = logging.getLogger()
    root_logger.addHandler(log_handler)

    try:
        crew = create_crew(topic)
        result = crew.kickoff()
        error_occurred = False
    except Exception as exc:
        error_occurred = True
        error_text = traceback.format_exc()
    finally:
        # Restore stdout & remove our log handler
        sys.stdout = original_stdout
        root_logger.removeHandler(log_handler)

    # ── Display results ──────────────────────────────────────────────────────
    logs = log_buffer.getvalue()

    if error_occurred:
        status_placeholder.error("❌ An error occurred while running the crew.")
        st.subheader("🗒️ Logs")
        if logs:
            st.code(logs, language="text")
        st.subheader("❌ Error Details")
        st.code(error_text, language="python")
    else:
        status_placeholder.success("✅ Research completed!")
        st.subheader("🗒️ Logs")
        if logs:
            with st.expander("Show verbose logs", expanded=False):
                st.code(logs, language="text")
        else:
            st.info("No verbose logs captured.")
        st.subheader("📄 Result")
        # CrewOutput has a .raw attribute with the text; fallback to str()
        result_text = getattr(result, "raw", None) or str(result)
        st.markdown(result_text)
