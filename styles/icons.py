"""
============================================================
Heart Detective Design System
------------------------------------------------------------
File    : icons.py
Author  : Heart Detective Team
Version : 1.0

Description
-----------
Central Icon Registry.

Semua ikon yang digunakan dalam aplikasi harus diambil
dari file ini agar konsisten.

Jika di masa depan emoji diganti menjadi Material Icons,
Lucide, Heroicons, atau SVG, perubahan cukup dilakukan
di file ini.
============================================================
"""


class MedicalIcon:
    HEART = "❤️"
    ECG = "📈"
    STETHOSCOPE = "🩺"
    MEDICAL_RECORD = "📋"
    DIAGNOSIS = "🩻"
    PRESCRIPTION = "💊"


class PatientIcon:
    PATIENT = "👤"
    MALE = "👨"
    FEMALE = "👩"
    AGE = "🎂"
    OCCUPATION = "💼"
    LOCATION = "📍"


class NavigationIcon:
    HOME = "🏠"
    NEXT = "➡️"
    BACK = "⬅️"
    MENU = "☰"


class ActionIcon:
    START = "▶️"
    SAVE = "💾"
    EDIT = "✏️"
    DELETE = "🗑️"
    SEARCH = "🔍"
    REFRESH = "🔄"
    CLOSE = "❌"


class StatusIcon:
    SUCCESS = "✅"
    WARNING = "⚠️"
    ERROR = "❌"
    INFO = "ℹ️"


class ResultIcon:
    TROPHY = "🏆"
    STAR = "⭐"
    MEDAL = "🥇"
    TARGET = "🎯"


class DifficultyIcon:
    EASY = "🟢"
    MEDIUM = "🟠"
    HARD = "🔴"

__all__ = [
    "MedicalIcon",
    "PatientIcon",
    "NavigationIcon",
    "ActionIcon",
    "StatusIcon",
    "ResultIcon",
    "DifficultyIcon",
]