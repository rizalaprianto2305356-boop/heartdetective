"""
============================================================
Heart Detective
------------------------------------------------------------
File    : navigation_bar.py
Author  : Heart Detective Team
Version : 1.0.0

Description
-----------
Reusable bottom navigation bar with Previous (left) and
Next (right) action buttons.
============================================================
"""

from __future__ import annotations

import streamlit as st

from core.navigation import go_to
from styles.icons import NavigationIcon


def render_navigation_bar(
    prev_page: str | None = None,
    next_page: str | None = None,
    prev_label: str = "Sebelumnya",
    next_label: str = "Lanjut",
    next_disabled: bool = False,
    key_prefix: str = "nav",
) -> bool:
    """
    Render bottom navigation bar:
    - Tombol 'Sebelumnya' di kiri bawah (putih bersih / secondary)
    - Tombol 'Lanjut' di kanan bawah (biru / primary)

    Returns
    -------
    bool
        True if the Next button is clicked (useful if the caller
        needs to run validation/saving before navigating).
    """
    st.divider()

    col_prev, _, col_next = st.columns([1.2, 2.6, 1.4])

    with col_prev:
        if prev_page:
            if st.button(
                f"{NavigationIcon.BACK} {prev_label}",
                key=f"{key_prefix}_prev",
                type="secondary",
                use_container_width=True,
            ):
                go_to(prev_page)

    next_clicked = False
    with col_next:
        if next_page or next_label:
            next_clicked = st.button(
                f"{next_label} {NavigationIcon.NEXT}",
                key=f"{key_prefix}_next",
                type="primary",
                disabled=next_disabled,
                use_container_width=True,
            )
            if next_clicked and next_page:
                go_to(next_page)

    return next_clicked