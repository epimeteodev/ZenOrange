import re
import sys
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

MAX_WORDS = 100

CATEGORIES = [
    (
        "social_media",
        "Social networking feeds, microblogging, messaging apps, community forums (e.g., X, Instagram, Reddit, Discord, TikTok).",
    ),
    (
        "video_streaming",
        "Long-form or short-form video platforms, live streams, VOD services (e.g., YouTube, Twitch, Netflix).",
    ),
    (
        "videogame",
        "Video games, game launchers, esports platforms (e.g., Steam, League of Legends, Valorant).",
    ),
    (
        "adult_content",
        "NSFW websites, pornography, explicit media, dating apps.",
    ),
    (
        "shopping_ecommerce",
        "Online marketplaces, retail stores, deal aggregators (e.g., Amazon, eBay).",
    ),
    (
        "news_entertainment",
        "Tabloids, celebrity gossip, sports scores, non-technical news portals.",
    ),
    (
        "general_distraction",
        "Casual web browsing, memes, webcomics, browser mini-games, uncategorized time-wasters.",
    ),
    (
        "study_education",
        "Academic papers, LMS portals, educational videos, flashcards, encyclopedias (e.g., Coursera, Anki, Wikipedia, ArXiv).",
    ),
    (
        "work_productivity",
        "IDEs, code repositories, office suites, project management, email, documentation (e.g., VS Code, GitHub, Notion, Slack).",
    ),
    (
        "system_utility",
        "OS settings, file explorers, terminals, task managers, antivirus, native system dialogs.",
    ),
]


class OrangeZenHome(QMainWindow):
    def __init__(self, user_name: str = "someone"):
        super().__init__()
        self.user_name = user_name
        self._updating_text = False
        self.checkboxes: dict[str, QCheckBox] = {}

        self.setWindowTitle("ORANGEZEN")
        self.resize(1080, 680)
        self.setMinimumSize(720, 500)

        self._build_ui()
        self._apply_theme()

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(24, 20, 24, 24)
        root_layout.setSpacing(14)

        # --- Header: [Logo Slot] ORANGEZEN ---
        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        self.logo_slot = QFrame()
        self.logo_slot.setObjectName("logoSlot")
        self.logo_slot.setFixedSize(36, 36)

        brand_label = QLabel("ORANGEZEN")
        brand_label.setObjectName("brandTitle")
        brand_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))

        header_layout.addWidget(self.logo_slot)
        header_layout.addWidget(brand_label)
        header_layout.addStretch(1)
        root_layout.addLayout(header_layout)

        # --- Head Title 2: Greetings someone ---
        greeting_label = QLabel(f"Greetings {self.user_name}")
        greeting_label.setObjectName("greetingTitle")
        greeting_label.setFont(QFont("Segoe UI", 22, QFont.Weight.DemiBold))
        root_layout.addWidget(greeting_label)

        # --- Two Symmetrical Parts ---
        columns_layout = QHBoxLayout()
        columns_layout.setSpacing(18)

        left_panel = self._build_left_category_panel()
        right_panel = self._build_right_addon_panel()

        columns_layout.addWidget(left_panel, stretch=1)
        columns_layout.addWidget(right_panel, stretch=1)

        root_layout.addLayout(columns_layout, stretch=1)

    def _build_left_category_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panelCard")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        heading = QLabel("Screen Categories")
        heading.setObjectName("sectionTitle")
        heading.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))

        subcopy = QLabel("Select categories to watch for matching apps and keywords.")
        subcopy.setObjectName("mutedText")
        subcopy.setWordWrap(True)

        layout.addWidget(heading)
        layout.addWidget(subcopy)

        # Scroll area strictly inside this container so not all checkboxes show at once
        scroll_area = QScrollArea()
        scroll_area.setObjectName("categoryScroll")
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setMaximumHeight(260)

        scroll_content = QWidget()
        scroll_content.setObjectName("scrollInner")
        items_layout = QVBoxLayout(scroll_content)
        items_layout.setContentsMargins(4, 4, 8, 4)
        items_layout.setSpacing(10)

        for key, description in CATEGORIES:
            row = QFrame()
            row.setObjectName("categoryRow")
            row_layout = QVBoxLayout(row)
            row_layout.setContentsMargins(10, 8, 10, 8)
            row_layout.setSpacing(3)

            cb = QCheckBox(key)
            cb.setObjectName("categoryCheckbox")
            cb.setFont(QFont("Segoe UI", 10, QFont.Weight.DemiBold))
            self.checkboxes[key] = cb

            desc_lbl = QLabel(description)
            desc_lbl.setObjectName("mutedText")
            desc_lbl.setWordWrap(True)

            row_layout.addWidget(cb)
            row_layout.addWidget(desc_lbl)
            items_layout.addWidget(row)

        items_layout.addStretch(1)
        scroll_area.setWidget(scroll_content)
        layout.addWidget(scroll_area)
        layout.addStretch(1)

        return panel

    def _build_right_addon_panel(self) -> QFrame:
        panel = QFrame()
        panel.setObjectName("panelCard")
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(10)

        heading = QLabel("Custom Add-On")
        heading.setObjectName("sectionTitle")
        heading.setFont(QFont("Segoe UI", 12, QFont.Weight.DemiBold))

        subcopy = QLabel(
            "Add custom keywords, app rules, or extra behaviors if the checkboxes aren't enough."
        )
        subcopy.setObjectName("mutedText")
        subcopy.setWordWrap(True)

        self.addon_textbox = QTextEdit()
        self.addon_textbox.setObjectName("addonBox")
        self.addon_textbox.setPlaceholderText(
            "Write your custom add-on instructions here (up to 100 words)..."
        )
        self.addon_textbox.textChanged.connect(self._enforce_word_limit)

        self.word_counter = QLabel(f"0 / {MAX_WORDS} words")
        self.word_counter.setObjectName("counterText")
        self.word_counter.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addWidget(heading)
        layout.addWidget(subcopy)
        layout.addWidget(self.addon_textbox, stretch=1)
        layout.addWidget(self.word_counter)

        return panel

    def _enforce_word_limit(self):
        if self._updating_text:
            return

        raw_text = self.addon_textbox.toPlainText()
        words = re.findall(r"\S+", raw_text)

        if len(words) > MAX_WORDS:
            self._updating_text = True
            cursor = self.addon_textbox.textCursor()
            pos = cursor.position()

            # Keep only the first MAX_WORDS words while preserving spacing cleanly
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

    def _apply_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f6f2ed;
            }
            QLabel {
                color: #2b2520;
            }
            QLabel#brandTitle {
                color: #9e4f23;
                letter-spacing: 1px;
            }
            QLabel#greetingTitle {
                color: #26201b;
            }
            QLabel#sectionTitle {
                color: #3a2e25;
            }
            QLabel#mutedText {
                color: #6c6259;
                font-size: 12px;
            }
            QLabel#counterText {
                color: #8f5b3a;
                font-size: 12px;
                font-weight: 600;
            }
            QFrame#logoSlot {
                background-color: #efe4d8;
                border: 1px dashed #c4875e;
                border-radius: 8px;
            }
            QFrame#panelCard {
                background-color: #fcfaf7;
                border: 1px solid #e4dad0;
                border-radius: 12px;
            }
            QScrollArea#categoryScroll {
                background-color: #f7f2ec;
                border: 1px solid #e3d8cc;
                border-radius: 8px;
            }
            QWidget#scrollInner {
                background-color: #f7f2ec;
            }
            QFrame#categoryRow {
                background-color: #fcfaf7;
                border: 1px solid #ece3d9;
                border-radius: 8px;
            }
            QCheckBox#categoryCheckbox {
                color: #2b2520;
                spacing: 8px;
            }
            QCheckBox#categoryCheckbox::indicator {
                width: 16px;
                height: 16px;
                border-radius: 4px;
                border: 1.5px solid #b57b54;
                background-color: #ffffff;
            }
            QCheckBox#categoryCheckbox::indicator:checked {
                background-color: #b85d28;
                border-color: #b85d28;
            }
            QTextEdit#addonBox {
                background-color: #f7f2ec;
                color: #2b2520;
                border: 1px solid #dfd3c6;
                border-radius: 8px;
                padding: 10px;
                font-size: 13px;
            }
            QTextEdit#addonBox:focus {
                border: 1.5px solid #b85d28;
            }
            QScrollBar:vertical {
                background: #efe7de;
                width: 9px;
                margin: 2px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical {
                background: #c89f82;
                min-height: 24px;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #b07a56;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = OrangeZenHome(user_name="someone")
    window.show()
    sys.exit(app.exec())