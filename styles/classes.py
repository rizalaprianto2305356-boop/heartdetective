"""
============================================================
Heart Detective Design System
------------------------------------------------------------
File    : classes.py
Author  : Heart Detective Team
Version : 1.0

Description
-----------
Central CSS Class Registry.

Seluruh nama CSS class didefinisikan di file ini agar
tidak ada hardcoded string yang tersebar di project.
============================================================
"""


class LayoutClass:
    PAGE = "page"
    CONTAINER = "container"
    SECTION = "section"
    GRID = "grid"
    FLEX = "flex"


class TypographyClass:
    APP_TITLE = "app-title"
    PAGE_TITLE = "page-title"
    SECTION_TITLE = "section-title"
    CARD_TITLE = "card-title"
    SUBTITLE = "subtitle"
    BODY = "body-text"
    CAPTION = "caption"


class CardClass:
    CARD = "card"
    PATIENT_CARD = "patient-card"
    MEDICAL_CARD = "medical-card"
    ECG_CARD = "ecg-card"
    RESULT_CARD = "result-card"


class ButtonClass:
    PRIMARY = "btn-primary"
    SECONDARY = "btn-secondary"
    SUCCESS = "btn-success"
    DANGER = "btn-danger"
    OUTLINE = "btn-outline"


class BadgeClass:
    BADGE = "badge"
    EASY = "badge-easy"
    MEDIUM = "badge-medium"
    HARD = "badge-hard"


class ProgressClass:
    CONTAINER = "progress-container"
    STEP = "progress-step"
    ACTIVE = "progress-active"
    COMPLETED = "progress-completed"


class FormClass:
    INPUT = "input"
    TEXTAREA = "textarea"
    SELECT = "select"


class UtilityClass:
    CENTER = "text-center"
    LEFT = "text-left"
    RIGHT = "text-right"

    HIDDEN = "hidden"

    SHADOW = "shadow"

    ROUNDED = "rounded"


__all__ = [
    "LayoutClass",
    "TypographyClass",
    "CardClass",
    "ButtonClass",
    "BadgeClass",
    "ProgressClass",
    "FormClass",
    "UtilityClass",
]