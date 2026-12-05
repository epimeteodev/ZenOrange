import os
import re
import sys
from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from main_page import ZenOrangeHome

APP_ORG = "ZenOrange"
APP_NAME = "ZenOrange"
KEY_WELCOME_DONE = "welcome_completed"
KEY_USER_NAME = "user_name"

MAX_NAME_LENGTH = 24
LOGO_FILENAME = "zenorange_logo.png"
LOGO_SIZE = 200


def _pick_font_family(candidates: list[str], fallback: str) -> str:
    available = set(QFontDatabase.families())
    for name in candidates:
        if name in available:
            return name
    return fallback


def _pick_app_fonts() -> tuple[str, str]:
    display = _pick_font_family(
        [
            "Montserrat",
            "Outfit",
            "Plus Jakarta Sans",
            "Inter",
            "SF Pro Display",
            "Avenir Next",
            "Segoe UI",
        ],
        "Segoe UI",
    )
    ui = _pick_font_family(
        ["Plus Jakarta Sans", "Inter", "SF Pro Display", "Avenir Next", "Segoe UI"],
        "Segoe UI",
    )
    return display, ui


def _make_font(family: str, size: int, weight=QFont.Weight.Normal, spacing: float = 0.0) -> QFont:
    font = QFont(family, size, weight)
    if spacing:
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, spacing)
    return font


def _make_bronze_drawer_shadow() -> QGraphicsDropShadowEffect:
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(34)
    shadow.setOffset(0, 10)
    shadow.setColor(QColor(15, 8, 3, 230))
    return shadow


def _clean_name(raw: str) -> str:
    return re.sub(r"\s+", " ", raw).strip()


def _as_bool(value) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in ("true", "1", "yes")


class WelcomeWindow(QMainWindow):
    name_submitted = Signal(str)

    def __init__(self, display_family: str | None = None, ui_family: str | None = None):
        super().__init__()
        picked_display, picked_ui = _pick_app_fonts()
        self.display_family = display_family or picked_display
        self.ui_family = ui_family or picked_ui
        self._submitted = False

        self.setWindowTitle("Welcome to ZENORANGE")
        self._apply_initial_size()
        self._build_ui()
        self._apply_theme()
        self._update_button_state()

    def _apply_initial_size(self):
        screen = self.screen()
        if screen is not None:
            available = screen.availableGeometry()
            width = min(900, int(available.width() * 0.9))
            height = min(760, int(available.height() * 0.9))
        else:
            width, height = 860, 700
        self.resize(width, height)
        self.setMinimumSize(420, 380)

    def _build_logo_widget(self) -> QLabel:
        logo = QLabel()
        logo.setFixedSize(LOGO_SIZE, LOGO_SIZE)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, LOGO_FILENAME)

        pixmap = QPixmap(logo_path) if os.path.exists(logo_path) else QPixmap()

        if not pixmap.isNull():
            dpr = self.devicePixelRatioF()
            target = int(LOGO_SIZE * dpr)
            scaled = pixmap.scaled(
                target,
                target,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            scaled.setDevicePixelRatio(dpr)
            logo.setPixmap(scaled)
            logo.setObjectName("logoImage")
        else:
            logo.setObjectName("logoSlot")

        return logo

    def _make_label(self, text: str, object_name: str, font: QFont, wrap: bool = False) -> QLabel:
        label = QLabel(text)
        label.setObjectName(object_name)
        label.setFont(font)
        label.setWordWrap(wrap)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return label

    def _build_ui(self):
        scroll = QScrollArea()
        scroll.setObjectName("welcomeScroll")
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCentralWidget(scroll)

        content = QWidget()
        content.setObjectName("welcomeContent")
        scroll.setWidget(content)

        outer = QVBoxLayout(content)
        outer.setContentsMargins(32, 32, 32, 32)
        outer.addStretch(1)

        card_row = QHBoxLayout()
        card_row.addStretch(1)
        card_row.addWidget(self._build_card(), stretch=10)
        card_row.addStretch(1)
        outer.addLayout(card_row)

        outer.addStretch(1)

    def _build_card(self) -> QFrame:
        card = QFrame()
        card.setObjectName("welcomeCard")
        card.setMaximumWidth(600)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        card.setGraphicsEffect(_make_bronze_drawer_shadow())

        layout = QVBoxLayout(card)
        layout.setContentsMargins(40, 38, 40, 40)
        layout.setSpacing(14)

        logo = self._build_logo_widget()
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignHCenter)

        layout.addWidget(
            self._make_label(
                "ZENORANGE",
                "brandTitle",
                _make_font(self.display_family, 24, QFont.Weight.DemiBold, 5.0),
            )
        )

        layout.addSpacing(10)

        layout.addWidget(
            self._make_label(
                "Hey there, welcome in",
                "welcomeHeading",
                _make_font(self.display_family, 26, QFont.Weight.Light, 1.0),
            )
        )

        layout.addWidget(
            self._make_label(
                "Glad you're here. Studying takes enough effort without feeds, streams, "
                "and pings pulling you off track every few minutes. ZENORANGE gives you "
                "a quieter space to sit down and get things done—on your terms.\n\n"
                "Before we jump in, what name should I put on your study space?",
                "welcomeMessage",
                _make_font(self.ui_family, 12, QFont.Weight.Normal, 0.2),
                wrap=True,
            )
        )

        layout.addSpacing(8)

        self.name_input = QLineEdit()
        self.name_input.setObjectName("nameInput")
        self.name_input.setFont(_make_font(self.ui_family, 14, QFont.Weight.Normal, 0.3))
        self.name_input.setMaxLength(MAX_NAME_LENGTH)
        self.name_input.setPlaceholderText("What should we call you?")
        self.name_input.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.name_input.setMinimumHeight(54)
        self.name_input.textChanged.connect(self._update_button_state)
        self.name_input.returnPressed.connect(self._submit)
        layout.addWidget(self.name_input)

        self.continue_button = QPushButton("LET'S GO")
        self.continue_button.setObjectName("continueButton")
        self.continue_button.setFont(_make_font(self.ui_family, 13, QFont.Weight.DemiBold, 1.2))
        self.continue_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.continue_button.setMinimumHeight(54)
        self.continue_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.continue_button.clicked.connect(self._submit)
        layout.addWidget(self.continue_button)

        return card

    def showEvent(self, event):
        super().showEvent(event)
        self.name_input.setFocus()

    def _update_button_state(self):
        self.continue_button.setEnabled(bool(_clean_name(self.name_input.text())))

    def _submit(self):
        name = _clean_name(self.name_input.text())
        if not name or self._submitted:
            return
        self._submitted = True
        self.name_submitted.emit(name)

    def _apply_theme(self):
        ui_font = self.ui_family
        display_font = self.display_family
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #090a0d;
                font-family: "{ui_font}";
            }}
            QScrollArea#welcomeScroll, QWidget#welcomeContent {{
                background-color: #090a0d;
                border: none;
            }}
            QFrame#welcomeCard {{
                background-color: #14161b;
                border: 2px solid #4a2d1b;
                border-radius: 20px;
            }}
            QLabel {{
                color: #ece8e3;
            }}
            QLabel#brandTitle {{
                color: #d47a43;
                font-family: "{display_font}";
            }}
            QLabel#welcomeHeading {{
                color: #f5f2ed;
                font-family: "{display_font}";
            }}
            QLabel#welcomeMessage {{
                color: #b3aca3;
                font-family: "{ui_font}";
                font-size: 14px;
            }}
            QLabel#logoSlot {{
                background-color: #1c1815;
                border: 1px dashed #9e5b32;
                border-radius: 16px;
            }}
            QLabel#logoImage {{
                background-color: transparent;
                border: none;
            }}
            QLineEdit#nameInput {{
                background-color: #101217;
                color: #f4f1ec;
                font-family: "{ui_font}";
                border: 2px solid #2c3240;
                border-radius: 12px;
                padding: 8px 16px;
                selection-background-color: #c46a35;
            }}
            QLineEdit#nameInput:focus {{
                border: 2px solid #c46a35;
            }}
            QPushButton#continueButton {{
                background-color: #c46a35;
                color: #ffffff;
                font-family: "{ui_font}";
                border: 2px solid #d97c43;
                border-radius: 12px;
                padding: 10px 18px;
            }}
            QPushButton#continueButton:hover {{
                background-color: #d4763e;
                border: 2px solid #e68c53;
            }}
            QPushButton#continueButton:pressed {{
                background-color: #a85a2c;
            }}
            QPushButton#continueButton:disabled {{
                background-color: #14161b;
                color: #5c574f;
                border: 2px solid #272c38;
            }}
            QScrollBar:vertical {{
                background: #14161b;
                width: 9px;
                margin: 2px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical {{
                background: #6e452c;
                min-height: 28px;
                border-radius: 4px;
            }}
            QScrollBar::handle:vertical:hover {{
                background: #9e5d36;
            }}
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0px;
            }}
            QScrollBar:horizontal {{
                background: #14161b;
                height: 9px;
                margin: 2px;
                border-radius: 4px;
            }}
            QScrollBar::handle:horizontal {{
                background: #6e452c;
                min-width: 28px;
                border-radius: 4px;
            }}
            QScrollBar::handle:horizontal:hover {{
                background: #9e5d36;
            }}
            QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{
                width: 0px;
            }}
        """)


class AppController:
    def __init__(self, reset: bool = False):
        self.settings = QSettings(APP_ORG, APP_NAME)
        if reset:
            self.settings.clear()
            self.settings.sync()

        self.display_family, self.ui_family = _pick_app_fonts()
        self.welcome: WelcomeWindow | None = None
        self.home: ZenOrangeHome | None = None

    def start(self):
        welcome_done = _as_bool(self.settings.value(KEY_WELCOME_DONE, False))
        saved_name = _clean_name(str(self.settings.value(KEY_USER_NAME, "") or ""))

        if welcome_done and saved_name:
            self._show_home(saved_name)
        else:
            self._show_welcome()

    def _show_welcome(self):
        self.welcome = WelcomeWindow(self.display_family, self.ui_family)
        self.welcome.name_submitted.connect(self._on_name_submitted)
        self.welcome.show()

    def _on_name_submitted(self, name: str):
        self.settings.setValue(KEY_USER_NAME, name)
        self.settings.setValue(KEY_WELCOME_DONE, True)
        self.settings.sync()

        self._show_home(name)

        if self.welcome is not None:
            self.welcome.close()
            self.welcome.deleteLater()
            self.welcome = None

    def _show_home(self, name: str):
        self.home = ZenOrangeHome(user_name=name)
        self.home.show()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    controller = AppController(reset=True)
    controller.start()
    sys.exit(app.exec())