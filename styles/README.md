# ❤️ Heart Detective Design System

Version: 1.0

---

# Overview

Heart Detective menggunakan pendekatan **Modern Medical Simulation**.

Tujuan utama desain adalah memberikan pengalaman seperti seorang dokter muda (koas) yang sedang menangani pasien di rumah sakit.

Setiap komponen UI harus mendukung pengalaman belajar, bukan sekadar menampilkan informasi.

---

# Design Principles

Semua tampilan Heart Detective harus mengikuti lima prinsip berikut:

- 🩺 Professional
- ✨ Modern
- 📚 Educational
- 🎯 Minimalist
- 🤝 Friendly

---

# Design Language

## Style

- Clean Interface
- Rounded Components
- Soft Shadow
- High Readability
- Consistent White Space

---

# Color Palette

| Token | Value | Usage |
|--------|--------|------|
| Primary | #E53935 | Primary Button, Highlight |
| Secondary | #1976D2 | Information |
| Background | #F5F7FA | App Background |
| Surface | #FFFFFF | Card Background |
| Border | #E5E7EB | Border |
| Text Primary | #263238 | Main Text |
| Text Secondary | #607D8B | Subtitle |
| Success | #43A047 | Correct Answer |
| Warning | #FB8C00 | Medium Difficulty |
| Danger | #D32F2F | Error / Hard Difficulty |

---

# Typography

Font Family

Inter

Hierarchy

| Element | Size | Weight |
|----------|------|--------|
| App Title | 36px | Bold |
| Page Title | 28px | Bold |
| Card Title | 24px | SemiBold |
| Section Title | 20px | SemiBold |
| Body | 16px | Regular |
| Caption | 14px | Regular |

---

# Layout

Spacing menggunakan sistem **8-point Grid**.

Spacing Token

| Token | Value |
|--------|-------|
| XS | 8px |
| SM | 16px |
| MD | 24px |
| LG | 32px |
| XL | 48px |

---

# Border Radius

| Token | Value |
|--------|-------|
| Small | 8px |
| Medium | 12px |
| Large | 16px |
| Extra Large | 24px |

---

# Shadow

Soft Shadow

0 6px 18px rgba(0,0,0,0.08)

---

# Component Rules

Semua komponen mengikuti Atomic Design.

Atoms

- Button
- Badge
- Icon
- Text Field

Molecules

- Patient Information
- Progress Step
- Decision Option

Organisms

- Patient Card
- Medical Record
- ECG Viewer
- AI Feedback
- Result Card

Pages

- Home
- Patient Selection
- Medical Record
- Observation
- ECG Analysis
- Clinical Decision
- Result

---

# UI Rules

✅ Gunakan Design Token dari `theme.py`

✅ Gunakan Icon dari `icons.py`

✅ Gunakan CSS Class dari `classes.py`

❌ Jangan hardcode warna

❌ Jangan hardcode spacing

❌ Jangan hardcode border radius

❌ Jangan membuat style inline jika bisa menggunakan CSS

---

# Naming Convention

Python

snake_case

CSS

kebab-case

Class

PascalCase

Constant

UPPER_CASE

---

# Accessibility

- Kontras warna harus mudah dibaca.
- Ukuran font minimum 14px.
- Tombol memiliki area klik yang nyaman.
- Jangan hanya mengandalkan warna untuk menyampaikan informasi (misalnya badge juga memiliki ikon atau teks).

---

# Future Roadmap

Design System akan digunakan oleh seluruh modul:

- Patient Selection
- Medical Record
- Observation
- ECG Analysis
- Diagnosis
- Clinical Decision
- AI Feedback
- Result

Semua perubahan desain harus dilakukan melalui Design System agar konsisten di seluruh aplikasi.