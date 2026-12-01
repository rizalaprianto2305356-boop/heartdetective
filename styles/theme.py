# ==========================================================
# COLOR SYSTEM
# ==========================================================

COLORS = {

    # ---------- Brand ----------
    "primary": "#E53935",
    "primary_dark": "#C62828",
    "secondary": "#1976D2",

    # ---------- Background ----------
    "background": "#F5F7FA",
    "surface": "#FFFFFF",
    "surface_variant": "#FAFAFA",

    # ---------- Text ----------
    "text_primary": "#263238",
    "text_secondary": "#607D8B",
    "text_disabled": "#9E9E9E",

    # ---------- Border ----------
    "border": "#E5E7EB",
    "divider": "#ECEFF1",

    # ---------- Status ----------
    "success": "#43A047",
    "warning": "#FB8C00",
    "danger": "#D32F2F",
    "info": "#1E88E5",

    # ---------- Interaction ----------
    "hover": "#F1F5F9",
    "pressed": "#ECEFF1",
    "disabled": "#E0E0E0",
}

# ==========================================================
# TYPOGRAPHY
# ==========================================================

FONT = {
    "family": "Inter"
}

FONT_SIZE = {
    "display": 40,
    "app_title": 36,
    "page_title": 28,
    "section_title": 22,
    "card_title": 24,
    "subtitle": 18,
    "body": 16,
    "caption": 14,
    "small": 12,
}

FONT_WEIGHT = {
    "light": 300,
    "regular": 400,
    "medium": 500,
    "semibold": 600,
    "bold": 700,
}

# ==========================================================
# SPACING SYSTEM
# ==========================================================

SPACING = {
    "xxs": 4,
    "xs": 8,
    "sm": 16,
    "md": 24,
    "lg": 32,
    "xl": 48,
    "xxl": 64,
}

# ==========================================================
# BORDER RADIUS
# ==========================================================

RADIUS = {
    "sm": 8,
    "md": 12,
    "lg": 16,
    "xl": 24,
    "pill": 999,
}

# ==========================================================
# SHADOW
# ==========================================================

SHADOW = {
    "soft": "0 6px 18px rgba(0,0,0,0.08)",
    "medium": "0 10px 30px rgba(0,0,0,0.12)",
    "strong": "0 14px 40px rgba(0,0,0,0.18)",
}

# ==========================================================
# LAYOUT
# ==========================================================

LAYOUT = {
    "page_width": 1200,
    "content_width": 1000,
    "sidebar_width": 280,
    "header_height": 72,
}

# ==========================================================
# CARD
# ==========================================================

CARD = {
    "width": 420,
    "padding": 24,
    "gap": 16,
    "image_size": 220,
}

# ==========================================================
# BUTTON
# ==========================================================

BUTTON = {
    "height": 56,
    "padding_x": 24,
    "padding_y": 12,
    "radius": 16,
    "icon_gap": 8,
}

# ==========================================================
# BADGE
# ==========================================================

BADGE = {
    "height": 32,
    "padding_x": 14,
    "radius": 999,
}

# ==========================================================
# PROGRESS
# ==========================================================

PROGRESS = {
    "step_size": 20,
    "line_height": 4,
    "gap": 56,
}

# ==========================================================
# ANIMATION
# ==========================================================

ANIMATION = {
    "fast": "150ms",
    "normal": "250ms",
    "slow": "350ms",
    "timing": "ease-in-out",
}

# ==========================================================
# Z-INDEX
# ==========================================================

Z_INDEX = {
    "base": 1,
    "dropdown": 100,
    "modal": 1000,
    "toast": 2000,
}

# ==========================================================
# BREAKPOINT SYSTEM
# ==========================================================

BREAKPOINT = {
    "mobile": 576,
    "tablet": 768,
    "desktop": 992,
    "wide": 1200,
}

# ==========================================================
# TRANSITION
# ==========================================================

TRANSITION = {
    "fast": "150ms ease",
    "normal": "250ms ease-in-out",
    "slow": "350ms ease-in-out",
}

# ==========================================================
# INPUT
# ==========================================================

INPUT = {
    "height": 48,
    "radius": 12,
    "padding_x": 16,
    "padding_y": 12,
}

# ==========================================================
# DESIGN SYSTEM INFO
# ==========================================================

DESIGN_SYSTEM = {
    "name": "Heart Detective Design System",
    "version": "1.0.0",
    "author": "Heart Detective Team",
}

# ==========================================================
# TOKEN REGISTRY
# ==========================================================

TOKENS = {
    "color": COLORS,
    "font": FONT,
    "font-size": FONT_SIZE,
    "font-weight": FONT_WEIGHT,
    "spacing": SPACING,
    "radius": RADIUS,
    "shadow": SHADOW,
    "layout": LAYOUT,
    "card": CARD,
    "button": BUTTON,
    "badge": BADGE,
    "progress": PROGRESS,
    "input": INPUT,
    "transition": TRANSITION,
    "breakpoint": BREAKPOINT,
    "z-index": Z_INDEX,
}

# ==========================================================
# TOKEN UNIT REGISTRY
# ==========================================================

TOKEN_UNITS = {

    # Pixel Based
    "spacing": "px",
    "radius": "px",
    "layout": "px",
    "card": "px",
    "button": "px",
    "badge": "px",
    "progress": "px",
    "input": "px",
    "font-size": "px",

    # Unitless
    "font-weight": "",
    "z-index": "",

    # String
    "color": "",
    "font": "",
    "shadow": "",
    "transition": "",
    "breakpoint": "px",
}

# ==========================================================
# CSS VARIABLE PREFIX
# ==========================================================

TOKEN_PREFIX = {
    "color": "color",
    "font": "font",
    "font-size": "font-size",
    "font-weight": "font-weight",
    "spacing": "spacing",
    "radius": "radius",
    "shadow": "shadow",
    "layout": "layout",
    "card": "card",
    "button": "button",
    "badge": "badge",
    "progress": "progress",
    "input": "input",
    "transition": "transition",
    "breakpoint": "breakpoint",
    "z-index": "z-index",
}