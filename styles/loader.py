"""
============================================================
Heart Detective Design System
------------------------------------------------------------
File    : loader.py
Author  : Heart Detective Team
Version : 1.1.0

Description
-----------
Load the complete Heart Detective Design System into
the Streamlit application.

Responsibilities
----------------
- Load Google Fonts
- Generate CSS Variables from theme.py
- Load global CSS
- Load component CSS

Public API
----------
load_design_system()
============================================================
"""

from pathlib import Path
from typing import Any

import streamlit as st

from . import theme


# ==========================================================
# CONSTANTS
# ==========================================================

CSS_DIRECTORY = Path(__file__).parent

STYLE_FILES = (
    "style.css",
    "components.css",
)


# ==========================================================
# PRIVATE HELPERS
# ==========================================================

def _inject_css(css: str) -> None:
    """
    Inject CSS into the current Streamlit application.
    """

    if not css.strip():
        return

    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True,
    )


@st.cache_data(show_spinner=False)
def _read_css_file(css_path: Path) -> str:
    """
    Read a CSS file from disk.

    The result is cached to avoid unnecessary disk I/O
    during Streamlit reruns.
    """

    return css_path.read_text(
        encoding="utf-8"
    )


def _dictionary_to_css(
    prefix: str,
    values: dict[str, Any],
    unit: str = "",
) -> str:
    """
    Convert a design token dictionary into CSS variables.

    Example
    -------
    {"primary": "#E53935"}

    becomes

    --color-primary: #E53935;
    """

    css_lines = []

    for key, value in values.items():

        suffix = unit if isinstance(
            value,
            (int, float),
        ) else ""

        css_lines.append(
            f"--{prefix}-{key}: {value}{suffix};"
        )

    return "\n".join(css_lines)


def _generate_css_variables() -> None:
    """
    Generate CSS variables from the design tokens.
    """

    css = [":root {"]

    for token_name, values in theme.TOKENS.items():

        prefix = theme.TOKEN_PREFIX[token_name]

        unit = theme.TOKEN_UNITS.get(
            token_name,
            "",
        )

        css.append(
            _dictionary_to_css(
                prefix=prefix,
                values=values,
                unit=unit,
            )
        )

    css.append("}")

    _inject_css("\n".join(css))


def _load_google_font() -> None:
    """
    Load Google Fonts used by the design system.
    """

    font_name = theme.FONT["family"]

    font_query = font_name.replace(
        " ",
        "+"
    )

    css = f"""
    @import url(
    'https://fonts.googleapis.com/css2?family={font_query}:wght@100;200;300;400;500;600;700;800;900&display=swap'
    );
    """

    _inject_css(css)


def _load_css_file(filename: str) -> None:
    """
    Load a CSS file from the styles directory.
    """

    css_path = CSS_DIRECTORY / filename

    if not css_path.exists():
        raise FileNotFoundError(
            "Unable to load Design System.\n"
            f"Missing CSS file: {css_path.name}"
        )

    css = _read_css_file(css_path)

    _inject_css(css)


# ==========================================================
# PUBLIC API
# ==========================================================

def load_design_system() -> None:
    """
    Load the complete Heart Detective Design System.
    """
    if not st.session_state.get("_google_font_loaded", False):
        _load_google_font()
        st.session_state["_google_font_loaded"] = True

    _generate_css_variables()

    for css_file in STYLE_FILES:
        _load_css_file(css_file)

    st.session_state[
        "_design_system_loaded"
    ] = True


__all__ = [
    "load_design_system",
]