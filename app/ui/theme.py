"""全局界面样式（浅色简洁风格）。"""

STYLE_SHEET = """
QWidget {
    font-family: "Microsoft YaHei", "Segoe UI", "PingFang SC", sans-serif;
    font-size: 13px;
    color: #2c3e50;
    background: #f5f7fa;
}
QMainWindow, QDialog { background: #f5f7fa; }

QLineEdit, QComboBox, QSpinBox, QDoubleSpinBox {
    background: #ffffff;
    border: 1px solid #d5dbe0;
    border-radius: 6px;
    padding: 6px 10px;
    selection-background-color: #3498db;
}
QLineEdit:focus, QComboBox:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border: 1px solid #3498db;
}

QPushButton {
    background: #3498db;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 7px 16px;
    font-weight: 600;
}
QPushButton:hover { background: #2f89c4; }
QPushButton:pressed { background: #287aa8; }
QPushButton:disabled { background: #b8c4cc; color: #f0f0f0; }

QPushButton#speakBtn {
    background: #ecf0f1;
    color: #2c3e50;
    padding: 5px 12px;
}
QPushButton#speakBtn:hover { background: #dfe6e9; }

QPushButton#quizSubmit {
    background: #16a085;
    padding: 5px 14px;
    font-size: 12px;
}
QPushButton#quizSubmit:hover { background: #138a72; }

QTabWidget::pane { border: 1px solid #e1e7ec; border-radius: 8px; background: #ffffff; }
QTabBar::tab {
    background: #eaeef2;
    padding: 8px 22px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
    margin-right: 3px;
    color: #54606b;
}
QTabBar::tab:selected { background: #ffffff; color: #2c3e50; font-weight: 600; }

QFrame#cardHeader {
    background: #ffffff;
    border: 1px solid #e1e7ec;
    border-radius: 10px;
}
QLabel#phonetic { color: #7f8c8d; font-size: 14px; padding-top: 6px; }
QLabel#starLabel { font-size: 13px; font-weight: 600; }
QLabel#hintLabel { color: #8a97a3; font-size: 12px; }
QLabel#quizTitle { font-size: 15px; font-weight: 700; color: #2c3e50; padding-top: 4px; }
QLabel#quizSection { font-weight: 700; color: #34495e; margin-top: 6px; }

QFrame#quizItem {
    background: #fbfcfd;
    border: 1px solid #e6ebef;
    border-radius: 8px;
}
QLabel#quizFeedback { font-size: 12px; }
QLabel#quizRef { color: #16a085; }

QTableWidget {
    background: #ffffff;
    border: 1px solid #e1e7ec;
    border-radius: 8px;
    gridline-color: #eef2f5;
}
QHeaderView::section {
    background: #eef2f5;
    padding: 6px;
    border: none;
    font-weight: 600;
    color: #54606b;
}
QScrollArea { border: none; background: transparent; }
QScrollBar:vertical { background: transparent; width: 10px; margin: 0; }
QScrollBar::handle:vertical { background: #c8d1d8; border-radius: 5px; min-height: 30px; }
QScrollBar::handle:vertical:hover { background: #b0bcc5; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }
"""
