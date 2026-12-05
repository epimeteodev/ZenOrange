import os
import re
import sys
import tempfile
from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QFont, QFontDatabase, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

MAX_WORDS = 100

# Logo image: place the file next to this script (png, jpg, svg...) or change the name here
LOGO_FILENAME = "zenorange_logo.png"
LOGO_SIZE = 200

# Only non-study distractions and focus-breaking habits for a student
STUDY_DISTRACTION_CATEGORIES = [
    (
        "Social Feeds & Chats",
        "Feeds, DMs, group chats, and social apps (X, Instagram, Reddit, Discord, TikTok).",
    ),
    (
        "Videos & Streams",
        "Videos, livestreams, and shows that pull you away from study (YouTube, Twitch, Netflix).",
    ),
    (
        "Games & Launchers",
        "Games, launchers, and lobbies (Steam, League of Legends, Valorant).",
    ),
    (
        "Shopping & Deals",
        "Online stores, wish lists, and deal browsing (Amazon, eBay).",
    ),
    (
        "News & Gossip",
        "Breaking news, sports scores, and celebrity or entertainment stories.",
    ),
    (
        "Adult & Dating Apps",
        "Explicit websites, NSFW media, and dating apps.",
    ),
]

CHECKMARK_SVG = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none">
  <path d="M5.5 12.5L10 17L18.5 7.5" stroke="#ffffff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def _pick_font_family(candidates: list[str], fallback: str) -> str:
    available = set(QFontDatabase.families())
    for name in candidates:
        if name in available:
            return name
    return fallback


def _create_checkmark_icon_path() -> str:
    tmp = tempfile.NamedTemporaryFile(mode="w", suffix=".svg", delete=False, encoding="utf-8")
    tmp.write(CHECKMARK_SVG)
    tmp.close()
    return tmp.name.replace("\\", "/")


def _make_bronze_drawer_shadow() -> QGraphicsDropShadowEffect:
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(34)
    shadow.setOffset(0, 10)
    shadow.setColor(QColor(15, 8, 3, 230))
    return shadow


class HoverDrawerFrame(QFrame):
    """Drawer frame that lights up its contour to the active focus orange on hover."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setProperty("hovered", False)

    def _refresh_style(self):
        style = self.style()
        if style is not None:
            style.unpolish(self)
            style.polish(self)
        self.update()

    def enterEvent(self, event):
        self.setProperty("hovered", True)
        self._refresh_style()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self.setProperty("hovered", False)
        self._refresh_style()
        super().leaveEvent(event)


class ZenOrangeHome(QMainWindow):
    def __init__(self, user_name: str = "someone"):
        super().__init__()
        self.user_name = user_name
        self._updating_text = False
        self.is_running = False
        self.checkboxes: dict[str, QCheckBox] = {}
        self._checkmark_path = _create_checkmark_icon_path()

        # Clean, premium geometric sans for brand + greeting
        self.display_family = _pick_font_family(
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
        self.ui_family = _pick_font_family(
            ["Plus Jakarta Sans", "Inter", "SF Pro Display", "Avenir Next", "Segoe UI"],
            "Segoe UI",
        )

        self.setWindowTitle("ZENORANGE")
        self._apply_initial_size()

        self._build_ui()
        self._apply_dark_theme()
        self._update_session_state()

    def _apply_initial_size(self):
        """Open at a size that always fits the current screen; keep it freely resizable."""
        screen = self.screen()
        if screen is not None:
            available = screen.availableGeometry()
            width = min(1160, int(available.width() * 0.9))
            height = min(860, int(available.height() * 0.9))
        else:
            width, height = 1100, 760
        self.resize(width, height)
        # Small minimum so the window can be shrunk; the page scrolls if content doesn't fit
        self.setMinimumSize(480, 400)

    def closeEvent(self, event):
        if os.path.exists(self._checkmark_path):
            try:
                os.remove(self._checkmark_path)
            except OSError:
                pass
        super().closeEvent(event)

    def _build_logo_widget(self) -> QLabel:
        """Logo slot: shows the image if found, otherwise the dashed blank placeholder."""
        logo = QLabel()
        logo.setFixedSize(LOGO_SIZE, LOGO_SIZE)
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)

        script_dir = os.path.dirname(os.path.abspath(__file__))
        logo_path = os.path.join(script_dir, LOGO_FILENAME)
        
        pixmap = QPixmap(logo_path) if os.path.exists(logo_path) else QPixmap()

        if not pixmap.isNull():
            # Render crisply on high-DPI screens, keep the original aspect ratio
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

    def _build_ui(self):
        # Whole page lives inside a scroll area: nothing is ever hidden in a small window
        self.page_scroll = QScrollArea()
        self.page_scroll.setObjectName("pageScroll")
        self.page_scroll.setWidgetResizable(True)
        self.page_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.page_scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setCentralWidget(self.page_scroll)

        central = QWidget()
        central.setObjectName("pageContent")
        self.page_scroll.setWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(32, 26, 32, 28)
        root_layout.setSpacing(18)

        # --- Header: [Logo Image] ZENORANGE ---
        header_layout = QHBoxLayout()
        header_layout.setSpacing(24)

        self.logo_slot = self._build_logo_widget()

        brand_font = QFont(self.display_family, 38, QFont.Weight.DemiBold)
        brand_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 6.0)

        brand_label = QLabel("ZENORANGE")
        brand_label.setObjectName("brandTitle")
        brand_label.setFont(brand_font)

        header_layout.addWidget(self.logo_slot, alignment=Qt.AlignmentFlag.AlignVCenter)
        header_layout.addWidget(brand_label, alignment=Qt.AlignmentFlag.AlignVCenter)
        header_layout.addStretch(1)
        root_layout.addLayout(header_layout)

        # --- Head Title 2: Greetings someone ---
        greeting_font = QFont(self.display_family, 22, QFont.Weight.Light)
        greeting_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.0)

        greeting_label = QLabel(f"Greetings, {self.user_name}")
        greeting_label.setObjectName("greetingTitle")
        greeting_label.setFont(greeting_font)
        root_layout.addWidget(greeting_label)

        # --- Two Symmetrical Parts ---
        columns_layout = QHBoxLayout()
        columns_layout.setContentsMargins(8, 6, 8, 10)
        columns_layout.setSpacing(26)

        left_panel = self._build_left_category_panel()
        right_column = self._build_right_column()

        columns_layout.addWidget(left_panel, stretch=1)
        columns_layout.addWidget(right_column, stretch=1)

        root_layout.addLayout(columns_layout, stretch=1)

    def _build_left_category_panel(self) -> QFrame:
        panel = HoverDrawerFrame()
        panel.setObjectName("panelCard")
        panel.setGraphicsEffect(_make_bronze_drawer_shadow())

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(10)

        heading_font = QFont(self.ui_family, 13, QFont.Weight.DemiBold)
        heading_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.4)

        heading = QLabel("Distractions to Flag While Studying")
        heading.setObjectName("sectionTitle")
        heading.setFont(heading_font)
        heading.setWordWrap(True)

        subcopy = QLabel("Check what pulls you away from studying so your study apps stay free.")
        subcopy.setObjectName("mutedText")
        subcopy.setFont(QFont(self.ui_family, 10))
        subcopy.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(subcopy)

        # Match the second panel's thicker outer margin around the container
        scroll_margin_layout = QVBoxLayout()
        scroll_margin_layout.setContentsMargins(14, 10, 14, 8)

        self.category_scroll = QScrollArea()
        self.category_scroll.setObjectName("categoryScroll")
        self.category_scroll.setWidgetResizable(True)
        self.category_scroll.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.category_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.category_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        # Small minimum: the list scrolls internally instead of forcing a huge window
        self.category_scroll.setMinimumHeight(200)

        scroll_content = QWidget()
        scroll_content.setObjectName("scrollInner")
        scroll_content.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        items_layout = QVBoxLayout(scroll_content)
        items_layout.setContentsMargins(10, 10, 10, 10)
        items_layout.setSpacing(12)

        for label_text, description in STUDY_DISTRACTION_CATEGORIES:
            row = QFrame()
            row.setObjectName("categoryRow")
            row.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

            row_layout = QVBoxLayout(row)
            row_layout.setContentsMargins(16, 14, 16, 14)
            row_layout.setSpacing(6)
            row_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)

            cb_font = QFont(self.ui_family, 13, QFont.Weight.DemiBold)
            cb_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.3)

            # Escape '&' as '&&' so Qt renders it visibly instead of treating it as a mnemonic
            cb = QCheckBox(label_text.replace("&", "&&"))
            cb.setObjectName("categoryCheckbox")
            cb.setFont(cb_font)
            self.checkboxes[label_text] = cb

            desc_lbl = QLabel(description)
            desc_lbl.setObjectName("mutedText")
            desc_lbl.setFont(QFont(self.ui_family, 10))
            desc_lbl.setWordWrap(True)

            row_layout.addWidget(cb)
            row_layout.addWidget(desc_lbl)

            items_layout.addWidget(row, stretch=1)

        self.category_scroll.setWidget(scroll_content)
        scroll_margin_layout.addWidget(self.category_scroll)
        layout.addLayout(scroll_margin_layout, stretch=1)

        return panel

    def _build_right_column(self) -> QWidget:
        """Right column: Add-On panel (half height) + Start/Stop card (other half)."""
        column = QWidget()
        column_layout = QVBoxLayout(column)
        column_layout.setContentsMargins(0, 0, 0, 0)
        column_layout.setSpacing(18)

        addon_panel = self._build_right_addon_panel()
        controls_panel = self._build_controls_panel()

        # Equal stretch => the add-on panel takes half the column height
        column_layout.addWidget(addon_panel, stretch=1)
        column_layout.addWidget(controls_panel, stretch=1)

        return column

    def _build_right_addon_panel(self) -> QFrame:
        panel = HoverDrawerFrame()
        panel.setObjectName("panelCard")
        panel.setGraphicsEffect(_make_bronze_drawer_shadow())

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 22, 24, 20)
        layout.setSpacing(10)

        heading_font = QFont(self.ui_family, 13, QFont.Weight.DemiBold)
        heading_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.4)

        heading = QLabel("Extra Add-On")
        heading.setObjectName("sectionTitle")
        heading.setFont(heading_font)

        subcopy = QLabel(
            "Add specific apps, sites, or study focus rules beyond the checkboxes."
        )
        subcopy.setObjectName("mutedText")
        subcopy.setFont(QFont(self.ui_family, 10))
        subcopy.setWordWrap(True)

        input_margin_layout = QVBoxLayout()
        input_margin_layout.setContentsMargins(14, 6, 14, 4)

        self.addon_textbox = QTextEdit()
        self.addon_textbox.setObjectName("addonBox")
        self.addon_textbox.setFont(QFont(self.ui_family, 14))
        self.addon_textbox.setMinimumHeight(70)
        self.addon_textbox.setPlaceholderText(
            "Write your custom add-on here (up to 100 words)..."
        )
        self.addon_textbox.textChanged.connect(self._enforce_word_limit)
        input_margin_layout.addWidget(self.addon_textbox)

        counter_font = QFont(self.ui_family, 9, QFont.Weight.DemiBold)
        counter_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.5)

        self.word_counter = QLabel(f"0 / {MAX_WORDS} words")
        self.word_counter.setObjectName("counterText")
        self.word_counter.setFont(counter_font)
        self.word_counter.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addWidget(heading)
        layout.addWidget(subcopy)
        layout.addLayout(input_margin_layout, stretch=1)
        layout.addWidget(self.word_counter)

        return panel

    def _build_controls_panel(self) -> QFrame:
        panel = HoverDrawerFrame()
        panel.setObjectName("panelCard")
        panel.setGraphicsEffect(_make_bronze_drawer_shadow())

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(24, 22, 24, 24)
        layout.setSpacing(10)

        heading_font = QFont(self.ui_family, 13, QFont.Weight.DemiBold)
        heading_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 0.4)

        heading = QLabel("Focus Session")
        heading.setObjectName("sectionTitle")
        heading.setFont(heading_font)

        self.status_label = QLabel("Ready to start")
        self.status_label.setObjectName("mutedText")
        self.status_label.setFont(QFont(self.ui_family, 10))

        layout.addWidget(heading)
        layout.addWidget(self.status_label)
        layout.addStretch(1)

        buttons_layout = QHBoxLayout()
        buttons_layout.setContentsMargins(14, 0, 14, 0)
        buttons_layout.setSpacing(16)

        button_font = QFont(self.ui_family, 13, QFont.Weight.DemiBold)
        button_font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.2)

        self.start_button = QPushButton("START")
        self.start_button.setObjectName("startButton")
        self.start_button.setFont(button_font)
        self.start_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.start_button.setMinimumHeight(50)
        self.start_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.start_button.clicked.connect(self._on_start_clicked)

        self.stop_button = QPushButton("STOP")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.setFont(button_font)
        self.stop_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.stop_button.setMinimumHeight(50)
        self.stop_button.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.stop_button.clicked.connect(self._on_stop_clicked)

        buttons_layout.addWidget(self.start_button, stretch=1)
        buttons_layout.addWidget(self.stop_button, stretch=1)
        layout.addLayout(buttons_layout)
        layout.addStretch(1)

        return panel

    def _on_start_clicked(self):
        if self.is_running:
            return
        self.is_running = True
        self._update_session_state()

    def _on_stop_clicked(self):
        if not self.is_running:
            return
        self.is_running = False
        self._update_session_state()

    def _update_session_state(self):
        # Start and Stop are mutually exclusive: only one is clickable at a time
        self.start_button.setEnabled(not self.is_running)
        self.stop_button.setEnabled(self.is_running)
        self.status_label.setText(
            "Session running - stay focused" if self.is_running else "Ready to start"
        )

    def _enforce_word_limit(self):
        if self._updating_text:
            return

        raw_text = self.addon_textbox.toPlainText()
        words = re.findall(r"\S+", raw_text)

        if len(words) > MAX_WORDS:
            self._updating_text = True
            cursor = self.addon_textbox.textCursor()
            pos = cursor.position()

            matches = list(re.finditer(r"\S+", raw_text))
            cutoff = matches[MAX_WORDS - 1].end()
            trimmed = raw_text[:cutoff]

            self.addon_textbox.setPlainText(trimmed)
            cursor = self.addon_textbox.textCursor()
            cursor.setPosition(min(pos, len(trimmed)))
            self.addon_textbox.setTextCursor(cursor)
            self._updating_text = False
            words = words[:MAX_WORDS]

        self.word_counter.setText(f"{len(words)} / {MAX_WORDS} words")

    def _apply_dark_theme(self):
        check_url = self._checkmark_path
        ui_font = self.ui_family
        self.setStyleSheet(f"""
            QMainWindow {{
                background-color: #090a0d;
                font-family: "{ui_font}";
            }}
            QScrollArea#pageScroll {{
                background-color: #090a0d;
                border: none;
            }}
            QWidget#pageContent {{
                background-color: #090a0d;
            }}
            QLabel {{
                color: #ece8e3;
            }}
            QLabel#brandTitle {{
                color: #d47a43;
            }}
            QLabel#greetingTitle {{
                color: #f5f2ed;
            }}
            QLabel#sectionTitle {{
                color: #e6dfd7;
            }}
            QLabel#mutedText {{
                color: #9e978e;
                font-size: 13px;
            }}
            QLabel#counterText {{
                color: #c87441;
                font-size: 12px;
                font-weight: 600;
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
            QFrame#panelCard {{
                background-color: #14161b;
                border: 2px solid #4a2d1b;
                border-radius: 16px;
            }}
            QFrame#panelCard[hovered="true"] {{
                border: 2px solid #c46a35;
            }}
            QFrame#panelCard[hovered="true"] QScrollArea#categoryScroll {{
                border: 2px solid #c46a35;
            }}
            QFrame#panelCard[hovered="true"] QTextEdit#addonBox {{
                border: 2px solid #c46a35;
            }}
            QScrollArea#categoryScroll,
            QScrollArea#categoryScroll:focus {{
                background-color: #101217;
                border: 2px solid #2c3240;
                border-radius: 12px;
            }}
            QWidget#scrollInner {{
                background-color: #101217;
            }}
            QFrame#categoryRow {{
                background-color: #181b22;
                border: 1px solid #272c38;
                border-radius: 10px;
            }}
            QCheckBox#categoryCheckbox {{
                color: #f0ece6;
                spacing: 12px;
                padding: 2px 0;
            }}
            QCheckBox#categoryCheckbox::indicator {{
                width: 24px;
                height: 24px;
                border-radius: 6px;
                border: 2px solid #9c5a32;
                background-color: #111317;
            }}
            QCheckBox#categoryCheckbox::indicator:hover {{
                border: 2px solid #d47a43;
                background-color: #1b1714;
            }}
            QCheckBox#categoryCheckbox::indicator:checked {{
                background-color: #c46a35;
                border: 2px solid #d97c43;
                image: url("{check_url}");
            }}
            QCheckBox#categoryCheckbox::indicator:checked:hover {{
                background-color: #d4763e;
                border: 2px solid #e68c53;
                image: url("{check_url}");
            }}
            QTextEdit#addonBox {{
                background-color: #101217;
                color: #f4f1ec;
                border: 2px solid #2c3240;
                border-radius: 12px;
                padding: 16px;
                font-family: "{ui_font}";
                font-size: 19px;
            }}
            QTextEdit#addonBox:focus {{
                background-color: #101217;
                color: #f4f1ec;
                border: 2px solid #c46a35;
            }}
            QPushButton#startButton {{
                background-color: #c46a35;
                color: #ffffff;
                border: 2px solid #d97c43;
                border-radius: 12px;
                padding: 10px 18px;
            }}
            QPushButton#startButton:hover {{
                background-color: #d4763e;
                border: 2px solid #e68c53;
            }}
            QPushButton#startButton:pressed {{
                background-color: #a85a2c;
            }}
            QPushButton#stopButton {{
                background-color: #181b22;
                color: #f0ece6;
                border: 2px solid #9c5a32;
                border-radius: 12px;
                padding: 10px 18px;
            }}
            QPushButton#stopButton:hover {{
                background-color: #221c18;
                border: 2px solid #d47a43;
            }}
            QPushButton#stopButton:pressed {{
                background-color: #14110f;
            }}
            QPushButton#startButton:disabled,
            QPushButton#stopButton:disabled {{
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


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ZenOrangeHome(user_name="someone")
    window.show()
    sys.exit(app.exec())