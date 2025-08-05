# ui/sidebar.py
from __future__ import annotations

from pathlib import Path
from typing import Dict, Any, Tuple, Optional
import streamlit as st


def render_sidebar(config) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """
    Render the left sidebar and return:
      - harvester_settings: dict with keys {run, lead_type, keywords, location, pages}
      - manual_enrich_settings: dict with keys {run, tool, input}
    The uploader here saves a user-provided SQLite file to config.DB_FILE
    and forces a rerun so the app immediately picks it up.
    """

    # ====== Header ======
    st.sidebar.title("LeadGen Pro Controls")

    # Optional: API usage summary widget (if available)
    try:
        from ui.components import display_api_usage_summary  # local import avoids cycles
        display_api_usage_summary(config)
    except Exception:
        pass

    # ====== Admin · Database ======
    st.sidebar.markdown("### Admin · Database")

    db_path = Path(config.DB_FILE)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    # Status line
    if db_path.exists():
        try:
            size_mb = db_path.stat().st_size / 1e6
            st.sidebar.caption(f"Current DB: `{db_path}` • {size_mb:.2f} MB")
        except Exception:
            st.sidebar.caption(f"Current DB: `{db_path}`")

    # Manual DB upload (saves to config.DB_FILE)
    up = st.sidebar.file_uploader(
        "Upload SQLite DB",
        type=["db", "sqlite"],
        key="db_uploader",
        help="Drop your .db/.sqlite file here. It will replace the current DB for this session."
    )
    if up is not None:
        with open(db_path, "wb") as f:
            f.write(up.getbuffer())
        try:
            size_mb = db_path.stat().st_size / 1e6
            st.sidebar.success(f"Saved {db_path} • {size_mb:.2f} MB")
        except Exception:
            st.sidebar.success(f"Saved {db_path}")
        st.rerun()

    st.sidebar.divider()

    # ====== AI DB Query (optional placeholder – keep if your app uses it) ======
    # If you already render an AI DB query section elsewhere, feel free to remove this block.
    ai_query = st.sidebar.text_input("Ask your database:", placeholder='e.g., "Find restaurants in Toronto"')
    if ai_query and st.sidebar.button("Ask Database", use_container_width=True, key="ask_db_btn"):
        # Your app may pick this up from session_state or another handler.
        st.session_state["generated_sql_for_ai_assistant"] = ai_query

    st.sidebar.divider()

    # ====== Lead Harvester Controls ======
    st.sidebar.subheader("Lead Harvester")

    lead_type = st.sidebar.selectbox(
        "Lead source",
        options=[
            "Google Places",
            "LinkedIn (person)",
            "LinkedIn (company)",
            "Open Street Map",
        ],
        index=0,
        key="lead_type_select",
    )

    location = st.sidebar.text_input(
        "Location / Region",
        value="Toronto",
        key="location_input",
    )

    keywords = st.sidebar.text_input(
        "Keywords / Title / Category",
        value="plumbing",
        key="keywords_input",
    )

    pages = st.sidebar.number_input(
        "Pages",
        min_value=1,
        max_value=10,
        value=1,
        step=1,
        key="pages_input",
        help="How many result pages to harvest (API/website permitting).",
    )

    run_harvest = st.sidebar.button("🚀 Harvest Leads", use_container_width=True, key="harvest_btn")

    harvester_settings: Dict[str, Any] = {
        "run": bool(run_harvest),
        "lead_type": (
            "Google Places" if lead_type == "Google Places"
            else "linkedin_person" if "person" in lead_type.lower()
            else "linkedin_company" if "company" in lead_type.lower()
            else "Open Street Map"
        ),
        "keywords": keywords.strip(),
        "location": location.strip(),
        "pages": int(pages),
    }

    st.sidebar.divider()

    # ====== Manual Enrichment ======
    st.sidebar.subheader("Manual Enrichment")

    tool = st.sidebar.selectbox(
        "Select Enrichment Tool",
        options=[
            "Browser Automation Report",
            "OCR from Image",
            "Email Finder",
            "Phone Finder",
        ],
        index=0,
        key="enrich_tool_select",
    )

    # Input control depends on tool
    user_input: Optional[Any] = None
    if tool == "OCR from Image":
        user_input = st.sidebar.file_uploader(
            "Upload image for OCR",
            type=["png", "jpg", "jpeg", "webp"],
            key="ocr_image_uploader",
        )
    else:
        user_input = st.sidebar.text_input(
            "Enter Company Name, Website, or Query",
            key="enrich_text_input",
        )

    run_enrich = st.sidebar.button("Run Enrichment", use_container_width=True, key="run_enrich_btn")

    manual_enrich_settings: Dict[str, Any] = {
        "run": bool(run_enrich),
        "tool": tool,
        "input": user_input,
    }

    # ====== Return both settings dicts to the main app ======
    return harvester_settings, manual_enrich_settings