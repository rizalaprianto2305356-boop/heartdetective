"""
============================================================
Heart Detective
------------------------------------------------------------
File    : app.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Main entry point for Heart Detective.

Responsibilities
----------------
- Configure Streamlit page
- Load Design System
- Initialize Navigation
- Route between views
============================================================
"""

from __future__ import annotations

import streamlit as st
from streamlit import components
import streamlit.components.v1 as components
from styles.loader import load_design_system

from core.navigation import (
    initialize,
    current_page,
    PAGE_START,
    PAGE_HOME,
    PAGE_STORY,
    PAGE_MEDICAL_RECORD,
    PAGE_ECG,
    PAGE_DIAGNOSIS,
    PAGE_DECISION,
    PAGE_FEEDBACK,
    PAGE_FINISH,
    PAGE_EVALUATOR,
    PAGE_AHP,
)

from views import (
    start,
    home,
    story,
    medical_record,
    ecg,
    diagnosis,
    decision,
    feedback,
    finish,
    evaluator,
    ahp,
)


# ==========================================================
# Streamlit Configuration
# ==========================================================

st.set_page_config(
    page_title="Heart Detective",
    page_icon="❤️",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ==========================================================
# Load Design System
# ==========================================================

load_design_system()


# ==========================================================
# Initialize Navigation
# ==========================================================

initialize()

page = current_page()

# ==========================================================
# Auto-Scroll to Top on Page Transition
# ==========================================================

if st.session_state.get("_last_rendered_page") != page:
    st.session_state["_last_rendered_page"] = page
    components.html(
        f"""
        <script>
            // Trigger scroll for page: {page}
            const doc = window.parent.document;
            const targets = [
                doc.querySelector('[data-testid="stAppViewContainer"]'),
                doc.querySelector('[data-testid="stMain"]'),
                doc.querySelector('section.main'),
                doc.documentElement,
                doc.body
            ];
            targets.forEach(el => {{
                if (el) {{
                    el.scrollTo({{ top: 0, behavior: 'instant' }});
                    el.scrollTop = 0;
                }}
            }});
            window.parent.scrollTo(0, 0);
        </script>
        """,
        height=0,
    )
    


# ==========================================================
# Router
# ==========================================================

if page == PAGE_START:

    start.show()


elif page == PAGE_HOME:

    home.show()


elif page == PAGE_STORY:

    story.show()


elif page == PAGE_MEDICAL_RECORD:

    medical_record.show()


elif page == PAGE_ECG:

    ecg.show()


elif page == PAGE_DIAGNOSIS:

    diagnosis.show()


elif page == PAGE_DECISION:

    decision.show()


elif page == PAGE_FEEDBACK:

    feedback.show()


elif page == PAGE_FINISH:

    finish.show()

elif page == PAGE_EVALUATOR:
    evaluator.show()

elif page == PAGE_AHP:
    ahp.show()
    
else:

    st.error(
        f"Unknown page: {page}"
    )