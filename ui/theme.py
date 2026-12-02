"""Fluent-inspired QSS themes (dark default, light optional) for the app."""

APP_NAME = "WebP Converter Pro"
APP_VERSION = "1.0.2"
APP_TAGLINE = "Fast, free, offline .webp → .png / .jpg conversion"
AUTHOR_LINE = "Program made by pinkythegawd (MikePinku)"
GITHUB_PROFILE = "https://github.com/pinkythegawd"
PROJECT_REPO = "https://github.com/pinkythegawd/webp-converter-pro"

DARK_QSS = """
* {
    font-family: "Segoe UI", "Segoe UI Variable", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: #EDEDF2;
    selection-background-color: #B83280;
}
QMainWindow, QWidget#Root { background-color: #1B1B21; }
QWidget#Sidebar { background-color: #202027; border-right: 1px solid #2C2C34; }
QWidget#Sidebar QLabel#BrandText { color: #EDEDF2; font-size: 15px; font-weight: 600; }
QWidget#Sidebar QLabel#BrandSub { color: #9A9AA8; font-size: 11px; }
QLabel#HeaderTitle { font-size: 20px; font-weight: 700; color: #FFFFFF; }
QLabel#HeaderSub { color: #9A9AA8; font-size: 12px; }
QLabel#SectionTitle { font-size: 14px; font-weight: 600; color: #FFFFFF; }

QPushButton {
    background-color: #2A2A33; border: 1px solid #3A3A45;
    border-radius: 8px; padding: 8px 16px; color: #EDEDF2;
}
QPushButton:hover { background-color: #33333E; border-color: #4A4A58; }
QPushButton:pressed { background-color: #26262F; }
QPushButton:disabled { color: #6A6A76; background-color: #232329; }

QPushButton#Accent {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #E4338C, stop:1 #7B3FE4);
    border: none; color: white; font-weight: 600; padding: 10px 22px;
}
QPushButton#Accent:hover { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
    stop:0 #EE4A9C, stop:1 #8A55F0); }
QPushButton#Accent:pressed { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
    stop:0 #C92A7C, stop:1 #6C35CC); }
QPushButton#Accent:disabled { background-color: #3A3A45; color: #777783; }

QPushButton#NavButton {
    background: transparent; border: none; border-radius: 8px;
    text-align: left; padding: 10px 14px; font-size: 13.5px; color: #C9C9D4;
}
QPushButton#NavButton:hover { background-color: #2A2A33; color: #FFFFFF; }
QPushButton#NavButton:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(228,51,140,60), stop:1 rgba(123,63,228,40));
    color: #FFD3EB; font-weight: 600;
}
QPushButton#Cancel { color: #FF8C86; }

QListWidget, QComboBox, QLineEdit, QSpinBox {
    background-color: #24242C; border: 1px solid #3A3A45;
    border-radius: 8px; padding: 6px 10px;
}
QListWidget { padding: 4px; }
QListWidget::item { border-radius: 6px; padding: 7px 9px; margin: 2px 2px; }
QListWidget::item:selected { background-color: #34343F; color: #FFFFFF; }
QListWidget::item:hover:!selected { background-color: #2B2B34; }

QComboBox::drop-down { border: none; width: 26px; }
QTabWidget::pane { border: none; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator, QRadioButton::indicator { width: 17px; height: 17px; }
QCheckBox::indicator:unchecked { border: 1px solid #4A4A58; border-radius: 5px; background: #24242C; }
QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 5px; border: none;
}

QSlider::groove:horizontal { height: 6px; border-radius: 3px; background: #34343F; }
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 16px; height: 16px; margin: -5px 0; border-radius: 8px;
    background: #FFFFFF; border: 2px solid #E4338C;
}

QProgressBar {
    background-color: #24242C; border: 1px solid #3A3A45;
    border-radius: 8px; height: 18px; text-align: center; color: #FFFFFF;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 7px;
}

QWidget#DropZone {
    background-color: #23232B; border: 2px dashed #4A4A58;
    border-radius: 14px;
}
QWidget#DropZone[active="true"] {
    background-color: #2C2233; border: 2px dashed #E4338C;
}
QWidget#DropZone QLabel { color: #B7B7C4; font-size: 14px; background: transparent; border: none; }
QWidget#DropZone QLabel#DropTitle { color: #FFFFFF; font-size: 19px; font-weight: 700; }

QFrame#Banner {
    background-color: #232334; border: 1px solid #3A3A55; border-radius: 10px;
}
QLabel#BannerTitle { color: #8BE9B8; font-weight: 600; font-size: 14px; }

QWidget#Card { background-color: #202027; border: 1px solid #2C2C34; border-radius: 12px; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #3A3A45; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 0; }
"""

LIGHT_QSS = """
* {
    font-family: "Segoe UI", "Segoe UI Variable", "Helvetica Neue", Arial, sans-serif;
    font-size: 13px;
    color: #26262E;
    selection-background-color: #E778B5;
}
QMainWindow, QWidget#Root { background-color: #F5F5F8; }
QWidget#Sidebar { background-color: #FFFFFF; border-right: 1px solid #E4E4EA; }
QWidget#Sidebar QLabel#BrandText { color: #26262E; font-size: 15px; font-weight: 600; }
QWidget#Sidebar QLabel#BrandSub { color: #86869A; font-size: 11px; }
QLabel#HeaderTitle { font-size: 20px; font-weight: 700; color: #141419; }
QLabel#HeaderSub { color: #86869A; font-size: 12px; }
QLabel#SectionTitle { font-size: 14px; font-weight: 600; color: #141419; }

QPushButton {
    background-color: #FFFFFF; border: 1px solid #DADAE2;
    border-radius: 8px; padding: 8px 16px; color: #26262E;
}
QPushButton:hover { background-color: #F1F1F5; border-color: #C6C6D2; }
QPushButton:pressed { background-color: #E9E9EF; }
QPushButton:disabled { color: #A0A0AE; background-color: #F3F3F6; }

QPushButton#Accent {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
        stop:0 #E4338C, stop:1 #7B3FE4);
    border: none; color: white; font-weight: 600; padding: 10px 22px;
}
QPushButton#Accent:hover { background-color: qlineargradient(x1:0, y1:0, x2:1, y2:1,
    stop:0 #EE4A9C, stop:1 #8A55F0); }
QPushButton#Accent:disabled { background-color: #D9D9E1; color: #9A9AA8; }

QPushButton#NavButton {
    background: transparent; border: none; border-radius: 8px;
    text-align: left; padding: 10px 14px; font-size: 13.5px; color: #55556A;
}
QPushButton#NavButton:hover { background-color: #F0F0F4; color: #141419; }
QPushButton#NavButton:checked {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
        stop:0 rgba(228,51,140,26), stop:1 rgba(123,63,228,20));
    color: #B12472; font-weight: 600;
}
QPushButton#Cancel { color: #C43A32; }

QListWidget, QComboBox, QLineEdit, QSpinBox {
    background-color: #FFFFFF; border: 1px solid #DADAE2;
    border-radius: 8px; padding: 6px 10px;
}
QListWidget { padding: 4px; }
QListWidget::item { border-radius: 6px; padding: 7px 9px; margin: 2px 2px; }
QListWidget::item:selected { background-color: #F3E4EF; color: #8A1D5C; }
QListWidget::item:hover:!selected { background-color: #F5F5F8; }

QComboBox::drop-down { border: none; width: 26px; }
QCheckBox { spacing: 8px; }
QCheckBox::indicator { width: 17px; height: 17px; }
QCheckBox::indicator:unchecked { border: 1px solid #C6C6D2; border-radius: 5px; background: #FFFFFF; }
QCheckBox::indicator:checked {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 5px; border: none;
}

QSlider::groove:horizontal { height: 6px; border-radius: 3px; background: #E0E0E8; }
QSlider::sub-page:horizontal {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 3px;
}
QSlider::handle:horizontal {
    width: 16px; height: 16px; margin: -5px 0; border-radius: 8px;
    background: #FFFFFF; border: 2px solid #E4338C;
}

QProgressBar {
    background-color: #ECECF1; border: 1px solid #DADAE2;
    border-radius: 8px; height: 18px; text-align: center; color: #3A3A46;
}
QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #E4338C, stop:1 #7B3FE4);
    border-radius: 7px;
}

QWidget#DropZone {
    background-color: #FAFAFC; border: 2px dashed #C6C6D2;
    border-radius: 14px;
}
QWidget#DropZone[active="true"] { background-color: #FDF0F8; border: 2px dashed #E4338C; }
QWidget#DropZone QLabel { color: #7A7A8C; font-size: 14px; background: transparent; border: none; }
QWidget#DropZone QLabel#DropTitle { color: #141419; font-size: 19px; font-weight: 700; }

QFrame#Banner { background-color: #EEF9F2; border: 1px solid #CBE9D7; border-radius: 10px; }
QLabel#BannerTitle { color: #1F7A4D; font-weight: 600; font-size: 14px; }

QWidget#Card { background-color: #FFFFFF; border: 1px solid #E4E4EA; border-radius: 12px; }
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 2px; }
QScrollBar::handle:vertical { background: #C6C6D2; border-radius: 4px; min-height: 30px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
QScrollBar:horizontal { height: 0; }
"""


def stylesheet_for(theme: str) -> str:
    return LIGHT_QSS if str(theme).lower() == "light" else DARK_QSS


def apply_theme(app, theme: str) -> None:
    app.setStyleSheet(stylesheet_for(theme))
