"""Fluent-inspired QSS (dark/light) with switchable accent schemes."""

APP_NAME = "WebP Converter Pro"
APP_VERSION = "1.1.0"
APP_TAGLINE = "Fast, free, offline .webp → .png / .jpg conversion"
AUTHOR_LINE = "Program made by pinkythegawd (MikePinku)"
GITHUB_PROFILE = "https://github.com/pinkythegawd"
PROJECT_REPO = "https://github.com/pinkythegawd/webp-converter-pro"

# Accent schemes: (start, mid, end) for the signature gradient.
ACCENTS = {
    "mikepinku":   ("#E4338C", "#B23AB8", "#7B3FE4"),
    "windowsblue": ("#0078D4", "#2C6FE4", "#0066FF"),
    "teal":        ("#00B294", "#0099BC", "#00778B"),
    "sunset":      ("#FF8C00", "#F7630C", "#E4338C"),
    "forest":      ("#107C10", "#0B6A0B", "#0EA36E"),
    "violet":      ("#8E2DE2", "#6A11CB", "#4B0082"),
}


def accent_colors(config_or_key) -> tuple[str, str, str]:
    if isinstance(config_or_key, str):
        key = config_or_key
    else:
        try:
            key = config_or_key.get("accent")
        except AttributeError:
            key = None
    return ACCENTS.get(key or "mikepinku", ACCENTS["mikepinku"])


def build_stylesheet(theme: str, accent: tuple[str, str, str]) -> str:
    a0, a1, a2 = accent
    dark = theme != "light"
    if dark:
        root_bg, side_bg, card_bg = "#1B1B21", "#202027", "#23232B"
        text, sub, brd = "#EDEDF2", "#9A9AA8", "#3A3A45"
        ctl_bg, ctl_brd, hover_bg = "#2A2A33", "#4A4A58", "#33333E"
        banner_title = "#8BE9B8"
        drop_bg = "#23232B"
        checked_bg = ("qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                      "stop:0 rgba(228,51,140,60), stop:1 rgba(123,63,228,40))")
    else:
        root_bg, side_bg, card_bg = "#F5F5F8", "#FFFFFF", "#FFFFFF"
        text, sub, brd = "#26262E", "#86869A", "#DADAE2"
        ctl_bg, ctl_brd, hover_bg = "#FFFFFF", "#DADAE2", "#F1F1F5"
        banner_title = "#1F7A4D"
        drop_bg = ctl_bg
        checked_bg = ("qlineargradient(x1:0,y1:0,x2:1,y2:0,"
                      "stop:0 rgba(228,51,140,26), stop:1 rgba(123,63,228,20))")
    return f"""
* {{
    font-family: "Segoe UI", "Segoe UI Variable", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: {text};
}}
QMainWindow, QWidget#Root {{ background-color: {root_bg}; }}
QWidget#Sidebar {{ background-color: {side_bg}; border-right: 1px solid {brd}; }}
QLabel#HeaderTitle {{ font-size: 20px; font-weight: 700; color: {text}; }}
QLabel#HeaderSub {{ color: {sub}; }}
QLabel#SectionTitle {{ font-size: 13px; font-weight: 600; color: {text}; }}

QPushButton {{
    background-color: {ctl_bg}; border: 1px solid {ctl_brd}; border-radius: 8px;
    padding: 8px 16px; color: {text};
}}
QPushButton:hover {{ background-color: {hover_bg}; }}
QPushButton:pressed {{ background-color: {root_bg}; }}
QPushButton:disabled {{ color: {sub}; }}

QPushButton#Accent {{
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {a0}, stop:0.55 {a1}, stop:1 {a2});
    border: none; color: white; font-weight: 600; padding: 10px 22px;
}}
QPushButton#Accent:hover {{
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 {a2}, stop:0.55 {a1}, stop:1 {a0});
}}
QPushButton#Accent:disabled {{ background-color: {brd}; color: {sub}; border: none; }}

QPushButton#NavButton {{
    background: transparent; border: none; border-radius: 8px; text-align: left;
    padding: 10px 14px; font-size: 13.5px; color: {text};
}}
QPushButton#NavButton:hover {{ background-color: {hover_bg}; }}
QPushButton#NavButton:checked {{ background-color: {checked_bg}; font-weight: 600; }}
QPushButton#Cancel {{ color: #FF8C86; }}

QListWidget, QComboBox, QLineEdit, QSpinBox, QPlainTextEdit {{
    background-color: {root_bg if dark else "#FFFFFF"};
    border: 1px solid {brd}; border-radius: 8px; padding: 5px 8px;
}}
QListWidget {{ padding: 4px; }}
QListWidget::item {{ border-radius: 6px; padding: 6px 9px; margin: 2px 2px; }}
QListWidget::item:selected {{ background-color: {hover_bg}; color: {text}; }}

QCheckBox {{ spacing: 8px; }}
QCheckBox::indicator {{ width: 17px; height: 17px; }}
QCheckBox::indicator:unchecked {{ border: 1px solid {brd}; border-radius: 5px; background: {ctl_bg}; }}
QCheckBox::indicator:checked {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {a0}, stop:1 {a2});
    border-radius: 5px; border: none;
}}

QSlider::groove:horizontal {{ height: 6px; border-radius: 3px; background: {brd}; }}
QSlider::sub-page:horizontal {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {a0}, stop:1 {a2});
    border-radius: 3px;
}}
QSlider::handle:horizontal {{
    width: 16px; height: 16px; margin: -5px 0; border-radius: 8px;
    background: #FFFFFF; border: 2px solid {a0};
}}

QProgressBar {{
    background-color: {ctl_bg}; border: 1px solid {brd};
    border-radius: 8px; height: 18px; text-align: center; color: {text};
}}
QProgressBar::chunk {{
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {a0}, stop:1 {a2});
    border-radius: 7px;
}}

QWidget#DropZone {{
    background-color: {drop_bg}; border: 2px dashed {brd}; border-radius: 14px;
}}
QWidget#DropZone[active="true"] {{
    background-color: {"#2C2233" if dark else "#FDF0F8"}; border: 2px dashed {a0};
}}
QWidget#DropZone QLabel {{ color: {sub}; background: transparent; border: none; }}
QWidget#DropZone QLabel#DropTitle {{ color: {text}; font-size: 19px; font-weight: 700; }}

QFrame#Banner {{ background-color: {card_bg}; border: 1px solid {brd}; border-radius: 10px; }}
QLabel#BannerTitle {{ color: {banner_title}; font-weight: 600; }}

QWidget#Card {{ background-color: {card_bg}; border: 1px solid {brd}; border-radius: 12px; }}
QScrollArea {{ border: none; background: transparent; }}
QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: {brd}; border-radius: 4px; min-height: 30px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QScrollBar:horizontal {{ height: 0; }}
"""


def stylesheet_for(theme_name: str, config) -> str:
    return build_stylesheet(theme_name, accent_colors(config))


def apply_theme(app, theme_name: str, config) -> None:
    app.setStyleSheet(stylesheet_for(theme_name, config))
