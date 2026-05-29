MAIN_STYLE = """
QMainWindow {
    background-color: #f8f9fa;
}

QWidget {
    color: #2c3e50;
    font-family: "Microsoft YaHei", "Segoe UI", sans-serif;
    font-size: 16px;
}

QGroupBox {
    border: 1px solid #ced4da;
    border-radius: 10px;
    margin-top: 16px;
    padding: 20px 14px 14px 14px;
    background-color: #ffffff;
    font-weight: bold;
    font-size: 17px;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 16px;
    padding: 0 12px;
    color: #495057;
}

QLabel {
    color: #343a40;
    background: transparent;
    border: none;
    font-size: 15px;
}

QLineEdit {
    background-color: #ffffff;
    border: 2px solid #dee2e6;
    border-radius: 6px;
    padding: 9px 14px;
    color: #212529;
    min-height: 36px;
    font-size: 15px;
    selection-background-color: #4dabf7;
    selection-color: #ffffff;
}

QLineEdit:focus {
    border: 2px solid #4dabf7;
}

QLineEdit[readOnly="true"] {
    background-color: #f1f3f5;
    border: 2px solid #dee2e6;
    color: #495057;
}

QComboBox {
    background-color: #ffffff;
    border: 2px solid #dee2e6;
    border-radius: 6px;
    padding: 9px 14px;
    color: #212529;
    min-height: 36px;
    font-size: 15px;
}

QComboBox:hover {
    border: 2px solid #4dabf7;
}

QComboBox::drop-down {
    border: none;
    width: 30px;
}

QComboBox QAbstractItemView {
    background-color: #ffffff;
    border: 2px solid #dee2e6;
    color: #212529;
    selection-background-color: #e7f5ff;
    selection-color: #1971c2;
    font-size: 15px;
}

QPushButton {
    background-color: #e9ecef;
    border: none;
    border-radius: 8px;
    padding: 10px 22px;
    color: #495057;
    font-weight: bold;
    font-size: 15px;
    min-height: 38px;
}

QPushButton:hover {
    background-color: #dee2e6;
    color: #212529;
}

QPushButton:pressed {
    background-color: #ced4da;
}

QPushButton[class="primary"] {
    background-color: #4dabf7;
    color: #ffffff;
}

QPushButton[class="primary"]:hover {
    background-color: #339af0;
}

QPushButton[class="primary"]:pressed {
    background-color: #228be6;
}

QPushButton[class="danger"] {
    background-color: #ff8787;
    color: #ffffff;
}

QPushButton[class="danger"]:hover {
    background-color: #ff6b6b;
}

QPushButton[class="danger"]:pressed {
    background-color: #fa5252;
}

QPushButton[class="success"] {
    background-color: #69db7c;
    color: #1b5e20;
}

QPushButton[class="success"]:hover {
    background-color: #51cf66;
}

QPushButton[class="success"]:pressed {
    background-color: #40c057;
}

QPushButton[class="warning"] {
    background-color: #ffd43b;
    color: #5c4813;
}

QPushButton[class="warning"]:hover {
    background-color: #fcc419;
}

QPushButton[class="warning"]:pressed {
    background-color: #fab005;
}

QCheckBox {
    spacing: 10px;
    color: #343a40;
    background: transparent;
    font-size: 15px;
}

QCheckBox::indicator {
    width: 22px;
    height: 22px;
    border-radius: 5px;
    border: 2px solid #adb5bd;
    background-color: #ffffff;
}

QCheckBox::indicator:checked {
    background-color: #4dabf7;
    border: 2px solid #339af0;
}

QCheckBox::indicator:hover {
    border: 2px solid #4dabf7;
}

QTextEdit {
    background-color: #1e1e2e;
    border: 2px solid #dee2e6;
    border-radius: 6px;
    padding: 12px;
    color: #a6e3a1;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 15px;
    selection-background-color: #4dabf7;
    selection-color: #ffffff;
}

QTextEdit:focus {
    border: 2px solid #4dabf7;
}

QScrollArea {
    background-color: transparent;
    border: none;
}

QScrollBar:vertical {
    background-color: #f1f3f5;
    width: 12px;
    border-radius: 6px;
}

QScrollBar::handle:vertical {
    background-color: #ced4da;
    border-radius: 6px;
    min-height: 30px;
}

QScrollBar::handle:vertical:hover {
    background-color: #adb5bd;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
    background: none;
}
"""

HEADER_STYLE = """
QFrame {
    background-color: #ffffff;
    border-bottom: 2px solid #e9ecef;
    border-radius: 0px;
}
"""

TITLE_LABEL_STYLE = """
QLabel {
    color: #212529;
    font-size: 30px;
    font-weight: bold;
    background: transparent;
    border: none;
}
"""

SUBTITLE_LABEL_STYLE = """
QLabel {
    color: #868e96;
    font-size: 14px;
    background: transparent;
    border: none;
}
"""

STATUS_CONNECTED = """
QLabel {
    color: #37b24d;
    font-weight: bold;
    font-size: 16px;
    background: transparent;
    border: none;
}
"""

STATUS_DISCONNECTED = """
QLabel {
    color: #f03e3e;
    font-weight: bold;
    font-size: 16px;
    background: transparent;
    border: none;
}
"""

WARNING_STYLE = """
QLabel {
    color: #2b8a3e;
    font-size: 15px;
    background: transparent;
    border: none;
}
"""

DANGER_WARNING_STYLE = """
QLabel {
    color: #e03131;
    font-size: 15px;
    font-weight: bold;
    background: transparent;
    border: none;
}
"""

LOG_AREA_STYLE = """
QTextEdit {
    background-color: #1e1e2e;
    border: 2px solid #dee2e6;
    border-radius: 6px;
    padding: 12px;
    color: #a6e3a1;
    font-family: "Consolas", "Courier New", monospace;
    font-size: 15px;
}
"""

WARNING_GROUP_STYLE = """
QGroupBox {
    border: 1px solid #fcc419;
    border-radius: 10px;
    margin-top: 16px;
    padding: 20px 14px 14px 14px;
    background-color: #fff9db;
}
QGroupBox::title {
    color: #e67700;
}
"""

DEVELOPER_LABEL_STYLE = """
QLabel {
    color: #adb5bd;
    font-size: 13px;
    background: transparent;
    border: none;
}
"""

DEVELOPER_LINK_STYLE = """
QLabel {
    color: #4dabf7;
    font-size: 13px;
    font-weight: bold;
    background: transparent;
    border: none;
}
"""
