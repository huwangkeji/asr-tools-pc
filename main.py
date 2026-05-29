import sys
import os
import json
from datetime import datetime
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QGroupBox, QLabel, QLineEdit, QPushButton, QComboBox, QCheckBox,
    QTextEdit, QScrollArea, QFrame, QGridLayout, QSplitter,
    QMessageBox, QSizePolicy, QFileDialog
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QIcon, QTextCursor

from serial_manager import SerialManager
from at_handler import ATCommandHandler, generate_random_imei, generate_random_mac, generate_random_sn, parse_at_value
from styles import (
    MAIN_STYLE, HEADER_STYLE, TITLE_LABEL_STYLE, SUBTITLE_LABEL_STYLE,
    STATUS_CONNECTED, STATUS_DISCONNECTED, WARNING_STYLE, DANGER_WARNING_STYLE,
    LOG_AREA_STYLE, WARNING_GROUP_STYLE, DEVELOPER_LABEL_STYLE, DEVELOPER_LINK_STYLE
)


class CommandWorker(QThread):
    finished = pyqtSignal(bool, str)
    progress = pyqtSignal(str)

    def __init__(self, func, *args, **kwargs):
        super().__init__()
        self.func = func
        self.args = args
        self.kwargs = kwargs

    def run(self):
        try:
            self.progress.emit("执行中...")
            success, result = self.func(*self.args, **self.kwargs)
            self.finished.emit(success, result)
        except Exception as e:
            self.finished.emit(False, f"执行异常: {str(e)}")


class ASRToolbox(QMainWindow):
    def __init__(self):
        super().__init__()
        self.serial_mgr = SerialManager()
        self.at_handler = ATCommandHandler(self.serial_mgr)
        self.worker = None
        self.factory_mode = False
        self._init_ui()
        self._connect_signals()
        self._refresh_ports()

    def _init_ui(self):
        self.setWindowTitle("ASR工具箱 v1.0")
        self.setStyleSheet(MAIN_STYLE)
        self.showFullScreen()

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(12, 6, 12, 6)
        main_layout.setSpacing(6)

        main_layout.addWidget(self._create_header())

        splitter = QSplitter(Qt.Vertical)
        splitter.setHandleWidth(3)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(6)
        content_layout.setContentsMargins(0, 4, 0, 0)

        content_layout.addWidget(self._create_port_section())
        content_layout.addWidget(self._create_device_info_section())
        content_layout.addWidget(self._create_identity_section())
        content_layout.addWidget(self._create_band_section())
        content_layout.addWidget(self._create_cell_lock_section())
        content_layout.addWidget(self._create_at_section())
        content_layout.addWidget(self._create_control_section())
        content_layout.addWidget(self._create_warning_section())
        content_layout.addStretch()

        scroll.setWidget(content)
        splitter.addWidget(scroll)
        splitter.addWidget(self._create_log_section())
        splitter.setStretchFactor(0, 4)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter, 1)

    def _create_header(self):
        header = QFrame()
        header.setFixedHeight(80)
        header.setStyleSheet(HEADER_STYLE)
        layout = QHBoxLayout(header)
        layout.setContentsMargins(15, 5, 15, 5)

        title = QLabel("ASR工具箱")
        title.setStyleSheet(TITLE_LABEL_STYLE)
        layout.addWidget(title)

        subtitle = QLabel("4G/5G通信硬件调试 · 参数烧录 · 维修工具")
        subtitle.setStyleSheet(SUBTITLE_LABEL_STYLE)
        layout.addWidget(subtitle)

        layout.addStretch()

        dev_frame = QFrame()
        dev_frame.setStyleSheet("QFrame { background: transparent; border: none; }")
        dev_layout = QVBoxLayout(dev_frame)
        dev_layout.setContentsMargins(0, 2, 0, 2)
        dev_layout.setSpacing(1)

        douyin = QLabel("抖音@NCYXF")
        douyin.setStyleSheet("QLabel { color: #4dabf7; font-size: 14px; font-weight: bold; background: transparent; border: none; }")
        douyin.setAlignment(Qt.AlignRight)
        dev_layout.addWidget(douyin)

        bilibili = QLabel("B站@氢境")
        bilibili.setStyleSheet("QLabel { color: #4dabf7; font-size: 14px; font-weight: bold; background: transparent; border: none; }")
        bilibili.setAlignment(Qt.AlignRight)
        dev_layout.addWidget(bilibili)

        layout.addWidget(dev_frame)

        self.status_label = QLabel("● 未连接")
        self.status_label.setStyleSheet(STATUS_DISCONNECTED)
        layout.addWidget(self.status_label)

        return header

    def _create_port_section(self):
        group = QGroupBox("串口连接")
        layout = QHBoxLayout(group)
        layout.setSpacing(10)

        layout.addWidget(QLabel("选择端口:"))
        self.port_combo = QComboBox()
        self.port_combo.setMinimumWidth(220)
        self.port_combo.setEditable(False)
        layout.addWidget(self.port_combo, 1)

        self.btn_refresh = QPushButton("刷新串口")
        layout.addWidget(self.btn_refresh)

        layout.addWidget(QLabel("波特率:"))
        self.baud_combo = QComboBox()
        self.baud_combo.addItems(["115200", "9600", "57600", "230400", "460800", "921600"])
        self.baud_combo.setCurrentText("115200")
        self.baud_combo.setFixedWidth(100)
        layout.addWidget(self.baud_combo)

        self.btn_connect = QPushButton("连接")
        self.btn_connect.setProperty("class", "primary")
        self.btn_connect.setFixedWidth(90)
        layout.addWidget(self.btn_connect)

        self.btn_disconnect = QPushButton("断开")
        self.btn_disconnect.setProperty("class", "danger")
        self.btn_disconnect.setFixedWidth(90)
        self.btn_disconnect.setEnabled(False)
        layout.addWidget(self.btn_disconnect)

        return group

    def _create_device_info_section(self):
        group = QGroupBox("设备信息（ICCID / WiFi）")
        layout = QGridLayout(group)
        layout.setSpacing(8)

        row = 0
        layout.addWidget(QLabel("ICCID:"), row, 0)
        self.iccid_display = QLineEdit()
        self.iccid_display.setReadOnly(True)
        self.iccid_display.setPlaceholderText("点击查询获取ICCID")
        layout.addWidget(self.iccid_display, row, 1, 1, 4)

        btn_query_iccid = QPushButton("查询ICCID")
        btn_query_iccid.setProperty("class", "primary")
        btn_query_iccid.clicked.connect(lambda: self._query_and_display_iccid())
        layout.addWidget(btn_query_iccid, row, 5)

        btn_query_all = QPushButton("查询全部信息")
        btn_query_all.setProperty("class", "success")
        btn_query_all.clicked.connect(self._query_all_device_info)
        layout.addWidget(btn_query_all, row, 6)

        row = 1
        layout.addWidget(QLabel("WiFi名称:"), row, 0)
        self.wifi_ssid_display = QLineEdit()
        self.wifi_ssid_display.setReadOnly(True)
        self.wifi_ssid_display.setPlaceholderText("点击查询获取WiFi名称")
        layout.addWidget(self.wifi_ssid_display, row, 1, 1, 4)

        btn_query_wifi = QPushButton("查询WiFi")
        btn_query_wifi.setProperty("class", "primary")
        btn_query_wifi.clicked.connect(self._query_wifi_info)
        layout.addWidget(btn_query_wifi, row, 5, 1, 2)

        row = 2
        layout.addWidget(QLabel("WiFi密码:"), row, 0)
        self.wifi_pwd_display = QLineEdit()
        self.wifi_pwd_display.setReadOnly(True)
        self.wifi_pwd_display.setPlaceholderText("点击查询获取WiFi密码")
        layout.addWidget(self.wifi_pwd_display, row, 1, 1, 4)

        btn_copy_ssid = QPushButton("复制WiFi名")
        btn_copy_ssid.clicked.connect(lambda: self._copy_to_clipboard(self.wifi_ssid_display.text()))
        layout.addWidget(btn_copy_ssid, row, 5)

        btn_copy_pwd = QPushButton("复制密码")
        btn_copy_pwd.clicked.connect(lambda: self._copy_to_clipboard(self.wifi_pwd_display.text()))
        layout.addWidget(btn_copy_pwd, row, 6)

        row = 3
        btn_export = QPushButton("导出配置文件")
        btn_export.setProperty("class", "success")
        btn_export.setMinimumHeight(38)
        btn_export.clicked.connect(self._export_device_config)
        layout.addWidget(btn_export, row, 0, 1, 3)

        btn_gen_and_export = QPushButton("一键生成并导出")
        btn_gen_and_export.setProperty("class", "danger")
        btn_gen_and_export.setMinimumHeight(38)
        btn_gen_and_export.clicked.connect(self._one_click_generate_and_export)
        layout.addWidget(btn_gen_and_export, row, 3, 1, 4)

        return group

    def _create_identity_section(self):
        group = QGroupBox("设备身份与基础参数烧录（三码读写）")
        layout = QGridLayout(group)
        layout.setSpacing(8)

        row = 0
        layout.addWidget(QLabel("IMEI:"), row, 0)
        self.imei_input = QLineEdit()
        self.imei_input.setPlaceholderText("15位IMEI号码")
        self.imei_input.setMaxLength(15)
        layout.addWidget(self.imei_input, row, 1, 1, 3)

        btn_imei_query = QPushButton("查询")
        btn_imei_query.setProperty("class", "primary")
        btn_imei_query.clicked.connect(lambda: self._run_command(self.at_handler.query_imei, "IMEI查询",
                          on_complete=lambda s, r: self.imei_input.setText(parse_at_value(r)) if s else None))
        layout.addWidget(btn_imei_query, row, 4)

        btn_imei_delete = QPushButton("删除")
        btn_imei_delete.setProperty("class", "danger")
        btn_imei_delete.clicked.connect(lambda: self._run_command(self.at_handler.delete_imei, "IMEI删除"))
        layout.addWidget(btn_imei_delete, row, 5)

        btn_imei_write = QPushButton("写入")
        btn_imei_write.setProperty("class", "warning")
        btn_imei_write.clicked.connect(lambda: self._write_imei())
        layout.addWidget(btn_imei_write, row, 6)

        row = 1
        layout.addWidget(QLabel("MAC:"), row, 0)
        self.mac_input = QLineEdit()
        self.mac_input.setPlaceholderText("如: AA:BB:CC:DD:EE:FF")
        self.mac_input.setMaxLength(17)
        layout.addWidget(self.mac_input, row, 1, 1, 3)

        btn_mac_query = QPushButton("查询")
        btn_mac_query.setProperty("class", "primary")
        btn_mac_query.clicked.connect(lambda: self._run_command(self.at_handler.query_mac, "MAC查询",
                          on_complete=lambda s, r: self.mac_input.setText(parse_at_value(r)) if s else None))
        layout.addWidget(btn_mac_query, row, 4)

        btn_mac_delete = QPushButton("删除")
        btn_mac_delete.setProperty("class", "danger")
        btn_mac_delete.clicked.connect(lambda: self._run_command(self.at_handler.delete_mac, "MAC删除"))
        layout.addWidget(btn_mac_delete, row, 5)

        btn_mac_write = QPushButton("写入")
        btn_mac_write.setProperty("class", "warning")
        btn_mac_write.clicked.connect(lambda: self._write_mac())
        layout.addWidget(btn_mac_write, row, 6)

        row = 2
        layout.addWidget(QLabel("SN:"), row, 0)
        self.sn_input = QLineEdit()
        self.sn_input.setPlaceholderText("产品序列号")
        layout.addWidget(self.sn_input, row, 1, 1, 3)

        btn_sn_query = QPushButton("查询")
        btn_sn_query.setProperty("class", "primary")
        btn_sn_query.clicked.connect(lambda: self._run_command(self.at_handler.query_sn, "SN查询",
                          on_complete=lambda s, r: self.sn_input.setText(parse_at_value(r)) if s else None))
        layout.addWidget(btn_sn_query, row, 4)

        btn_sn_delete = QPushButton("删除")
        btn_sn_delete.setProperty("class", "danger")
        btn_sn_delete.clicked.connect(lambda: self._run_command(self.at_handler.delete_sn, "SN删除"))
        layout.addWidget(btn_sn_delete, row, 5)

        btn_sn_write = QPushButton("写入")
        btn_sn_write.setProperty("class", "warning")
        btn_sn_write.clicked.connect(lambda: self._write_sn())
        layout.addWidget(btn_sn_write, row, 6)

        row = 3
        btn_new_device = QPushButton("一键新机")
        btn_new_device.setProperty("class", "danger")
        btn_new_device.setMinimumHeight(40)
        btn_new_device.clicked.connect(self._one_click_new_device)
        layout.addWidget(btn_new_device, row, 0, 1, 3)

        btn_random_fill = QPushButton("随机填充")
        btn_random_fill.setProperty("class", "warning")
        btn_random_fill.clicked.connect(self._random_fill)
        layout.addWidget(btn_random_fill, row, 3, 1, 2)

        btn_query_all_codes = QPushButton("查询三码")
        btn_query_all_codes.setProperty("class", "primary")
        btn_query_all_codes.clicked.connect(self._query_all_codes)
        layout.addWidget(btn_query_all_codes, row, 5, 1, 2)

        return group

    def _create_band_section(self):
        group = QGroupBox("射频频段与网络锁控（锁频/Band锁定）")
        layout = QGridLayout(group)
        layout.setSpacing(8)

        row = 0
        layout.addWidget(QLabel("频段值查询:"), row, 0)
        self.band_query_combo = QComboBox()
        self.band_query_combo.addItems([
            "请选择查询项",
            "当前锁定频段",
            "支持频段列表",
            "网络注册状态"
        ])
        layout.addWidget(self.band_query_combo, row, 1, 1, 2)

        btn_band_query = QPushButton("频段查询")
        btn_band_query.setProperty("class", "primary")
        btn_band_query.clicked.connect(self._query_band)
        layout.addWidget(btn_band_query, row, 3)

        layout.addWidget(QLabel("频段值:"), row, 4)
        self.band_value_input = QLineEdit()
        self.band_value_input.setPlaceholderText("如: 0x4 (B3)")
        layout.addWidget(self.band_value_input, row, 5, 1, 2)

        row = 1
        layout.addWidget(QLabel("硬件锁(Band Lock):"), row, 0, 1, 7)
        row = 2
        self.band_checks = {}
        bands = ["B1", "B2", "B3", "B5", "B7", "B8", "B20", "B28", "B38", "B40", "B41"]
        for i, band in enumerate(bands):
            cb = QCheckBox(f"锁{band}")
            self.band_checks[band] = cb
            if i < 6:
                layout.addWidget(cb, row, i, 1, 1)
            else:
                layout.addWidget(cb, row + 1, i - 6, 1, 1)

        row = row + 2
        btn_lock_bands = QPushButton("锁定选中频段")
        btn_lock_bands.setProperty("class", "warning")
        btn_lock_bands.clicked.connect(self._lock_bands)
        layout.addWidget(btn_lock_bands, row, 0, 1, 2)

        btn_clear_bands = QPushButton("清除锁频")
        btn_clear_bands.setProperty("class", "danger")
        btn_clear_bands.clicked.connect(lambda: self._run_command(self.at_handler.clear_band_lock, "清除锁频"))
        layout.addWidget(btn_clear_bands, row, 2, 1, 2)

        btn_query_signal = QPushButton("查询信号强度")
        btn_query_signal.setProperty("class", "primary")
        btn_query_signal.clicked.connect(lambda: self._run_command(self.at_handler.query_signal, "信号查询"))
        layout.addWidget(btn_query_signal, row, 4, 1, 2)

        btn_query_net = QPushButton("查询网络信息")
        btn_query_net.setProperty("class", "primary")
        btn_query_net.clicked.connect(lambda: self._run_command(self.at_handler.query_network_info, "网络查询"))
        layout.addWidget(btn_query_net, row, 6, 1, 1)

        return group

    def _create_cell_lock_section(self):
        group = QGroupBox("锁小区专区（Lock Cell ID）")
        layout = QGridLayout(group)
        layout.setSpacing(8)

        row = 0
        layout.addWidget(QLabel("BAND:"), row, 0)
        self.cell_band_input = QLineEdit()
        self.cell_band_input.setPlaceholderText("频段号 如: 3")
        layout.addWidget(self.cell_band_input, row, 1)

        layout.addWidget(QLabel("ARFCN:"), row, 2)
        self.cell_arfcn_input = QLineEdit()
        self.cell_arfcn_input.setPlaceholderText("绝对频点号")
        layout.addWidget(self.cell_arfcn_input, row, 3)

        layout.addWidget(QLabel("PCI:"), row, 4)
        self.cell_pci_input = QLineEdit()
        self.cell_pci_input.setPlaceholderText("物理小区标识")
        layout.addWidget(self.cell_pci_input, row, 5)

        btn_lock_cell = QPushButton("锁小区")
        btn_lock_cell.setProperty("class", "warning")
        btn_lock_cell.clicked.connect(self._lock_cell)
        layout.addWidget(btn_lock_cell, row, 6)

        btn_unlock_cell = QPushButton("解锁小区")
        btn_unlock_cell.setProperty("class", "danger")
        btn_unlock_cell.clicked.connect(lambda: self._run_command(self.at_handler.unlock_cell, "解锁小区"))
        layout.addWidget(btn_unlock_cell, row, 7)

        row = 1
        btn_query_cell = QPushButton("查询小区信息")
        btn_query_cell.setProperty("class", "primary")
        btn_query_cell.clicked.connect(lambda: self._run_command(self.at_handler.query_cell_info, "小区查询"))
        layout.addWidget(btn_query_cell, row, 0, 1, 2)

        hint = QLabel("锁小区会强制设备只接入指定基站，参数错误将导致断网！")
        hint.setStyleSheet(DANGER_WARNING_STYLE)
        layout.addWidget(hint, row, 2, 1, 6)

        return group

    def _create_at_section(self):
        group = QGroupBox("底层AT指令交互（自定义调试）")
        layout = QHBoxLayout(group)
        layout.setSpacing(10)

        layout.addWidget(QLabel("AT指令:"))
        self.at_input = QLineEdit()
        self.at_input.setPlaceholderText("输入AT指令，如 AT+CSQ / AT+CENG? / AT+CGSN")
        self.at_input.returnPressed.connect(self._send_custom_at)
        layout.addWidget(self.at_input, 1)

        layout.addWidget(QLabel("等待(秒):"))
        self.at_wait_spin = QComboBox()
        self.at_wait_spin.addItems(["0.5", "1.0", "1.5", "2.0", "3.0", "5.0"])
        self.at_wait_spin.setCurrentText("1.0")
        self.at_wait_spin.setFixedWidth(70)
        layout.addWidget(self.at_wait_spin)

        btn_send_at = QPushButton("发送")
        btn_send_at.setProperty("class", "primary")
        btn_send_at.clicked.connect(self._send_custom_at)
        layout.addWidget(btn_send_at)

        btn_quick_csq = QPushButton("CSQ")
        btn_quick_csq.setToolTip("查询信号强度")
        btn_quick_csq.clicked.connect(lambda: self._run_command(self.at_handler.query_signal, "CSQ"))
        layout.addWidget(btn_quick_csq)

        btn_quick_ceng = QPushButton("CENG")
        btn_quick_ceng.setToolTip("查询基站信息")
        btn_quick_ceng.clicked.connect(lambda: self._run_command(self.at_handler.query_cell_info, "CENG"))
        layout.addWidget(btn_quick_ceng)

        btn_quick_cops = QPushButton("COPS")
        btn_quick_cops.setToolTip("查询运营商")
        btn_quick_cops.clicked.connect(lambda: self._run_command(self.at_handler.query_network_info, "COPS"))
        layout.addWidget(btn_quick_cops)

        return group

    def _create_control_section(self):
        group = QGroupBox("设备系统状态控制")
        layout = QHBoxLayout(group)
        layout.setSpacing(15)

        self.chk_factory = QCheckBox("工厂模式")
        self.chk_factory.setStyleSheet("QCheckBox { font-weight: bold; color: #e03131; font-size: 16px; }")
        layout.addWidget(self.chk_factory)

        btn_sim1 = QPushButton("切卡1")
        btn_sim1.setProperty("class", "primary")
        btn_sim1.clicked.connect(lambda: self._run_command(lambda: self.at_handler.switch_sim(1), "切卡1"))
        layout.addWidget(btn_sim1)

        btn_sim2 = QPushButton("切卡2")
        btn_sim2.setProperty("class", "primary")
        btn_sim2.clicked.connect(lambda: self._run_command(lambda: self.at_handler.switch_sim(2), "切卡2"))
        layout.addWidget(btn_sim2)

        btn_speedtest = QPushButton("测速网站")
        btn_speedtest.setProperty("class", "success")
        btn_speedtest.clicked.connect(self._speed_test)
        layout.addWidget(btn_speedtest)

        btn_reboot = QPushButton("重启设备")
        btn_reboot.setProperty("class", "danger")
        btn_reboot.clicked.connect(self._reboot_device)
        layout.addWidget(btn_reboot)

        layout.addStretch()
        return group

    def _create_warning_section(self):
        group = QGroupBox("风险提示与安全机制")
        group.setStyleSheet(WARNING_GROUP_STYLE)
        layout = QVBoxLayout(group)
        layout.setSpacing(5)

        w1 = QLabel("工厂模式警告：修改完成后，请取消勾选工厂模式！否则开机可能无法进入后台。")
        w1.setStyleSheet(DANGER_WARNING_STYLE)
        w1.setWordWrap(True)
        layout.addWidget(w1)

        w2 = QLabel("锁频功能可能导致断网，如遇断网请勾选「清除锁频」即可恢复。")
        w2.setStyleSheet(WARNING_STYLE)
        w2.setWordWrap(True)
        layout.addWidget(w2)

        w3 = QLabel("修改IMEI/MAC/SN属于底层操作，请确保数据正确，错误写入可能导致设备异常。")
        w3.setStyleSheet(WARNING_STYLE)
        w3.setWordWrap(True)
        layout.addWidget(w3)

        return group

    def _create_log_section(self):
        group = QGroupBox("通信日志")
        layout = QVBoxLayout(group)
        layout.setSpacing(5)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMinimumHeight(100)
        self.log_text.setStyleSheet(LOG_AREA_STYLE)
        layout.addWidget(self.log_text)

        btn_layout = QHBoxLayout()
        btn_clear_log = QPushButton("清空日志")
        btn_clear_log.clicked.connect(self.log_text.clear)
        btn_layout.addWidget(btn_clear_log)
        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        return group

    def _connect_signals(self):
        self.btn_refresh.clicked.connect(self._refresh_ports)
        self.btn_connect.clicked.connect(self._connect_port)
        self.btn_disconnect.clicked.connect(self._disconnect_port)
        self.chk_factory.stateChanged.connect(self._toggle_factory_mode)

    def _log(self, msg, color=None):
        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)
        if color:
            cursor.insertHtml(f'<span style="color:{color};">{msg}</span><br>')
        else:
            cursor.insertText(msg + "\n")
        self.log_text.setTextCursor(cursor)
        self.log_text.ensureCursorVisible()

    def _set_buttons_enabled(self, enabled):
        for btn in self.findChildren(QPushButton):
            if btn not in [self.btn_refresh, self.btn_connect]:
                btn.setEnabled(enabled)
        if not enabled:
            self.btn_disconnect.setEnabled(False)

    def _refresh_ports(self):
        self.port_combo.clear()
        ports = SerialManager.get_available_ports()
        if ports:
            self.port_combo.addItems(ports)
            self._log(f"发现 {len(ports)} 个串口", "#4dabf7")
        else:
            self.port_combo.addItem("未检测到串口")
            self._log("未检测到可用串口", "#ff6b6b")

    def _connect_port(self):
        port = self.port_combo.currentText()
        if not port or port == "未检测到串口":
            QMessageBox.warning(self, "提示", "请先选择有效的串口！")
            return

        baud = int(self.baud_combo.currentText())
        self._log(f"正在连接 {port} @ {baud}...", "#4dabf7")

        success, msg = self.serial_mgr.connect(port, baud)
        if success:
            self._log(f"✅ {msg}", "#37b24d")
            self.status_label.setText("● 已连接")
            self.status_label.setStyleSheet(STATUS_CONNECTED)
            self.btn_connect.setEnabled(False)
            self.btn_disconnect.setEnabled(True)
            self.port_combo.setEnabled(False)
            self.baud_combo.setEnabled(False)
            self._set_buttons_enabled(True)
        else:
            self._log(f"❌ {msg}", "#ff6b6b")
            QMessageBox.critical(self, "连接失败", msg)

    def _disconnect_port(self):
        if self.factory_mode:
            reply = QMessageBox.question(
                self, "警告",
                "当前处于工厂模式！断开前建议先退出工厂模式，是否继续断开？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.No:
                return

        self.serial_mgr.disconnect()
        self._log("串口已断开", "#fab005")
        self.status_label.setText("● 未连接")
        self.status_label.setStyleSheet(STATUS_DISCONNECTED)
        self.btn_connect.setEnabled(True)
        self.btn_disconnect.setEnabled(False)
        self.port_combo.setEnabled(True)
        self.baud_combo.setEnabled(True)
        self._set_buttons_enabled(False)
        self.factory_mode = False
        self.chk_factory.setChecked(False)

    def _toggle_factory_mode(self, state):
        if not self.serial_mgr.is_connected:
            self.chk_factory.setChecked(False)
            return

        if state == Qt.Checked:
            reply = QMessageBox.warning(
                self, "工厂模式确认",
                "⚠ 即将进入工厂模式！\n\n"
                "工厂模式下可修改设备底层参数（IMEI/MAC/SN等）。\n"
                "修改完成后务必退出工厂模式，否则设备可能无法正常启动！\n\n"
                "确认进入工厂模式？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self._run_command(self.at_handler.enter_factory_mode, "进入工厂模式")
                self.factory_mode = True
            else:
                self.chk_factory.setChecked(False)
        else:
            if self.factory_mode:
                self._run_command(self.at_handler.exit_factory_mode, "退出工厂模式")
                self.factory_mode = False

    def _run_command(self, func, name, on_complete=None):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return

        if self.worker and self.worker.isRunning():
            QMessageBox.warning(self, "提示", "上一条指令尚未执行完毕，请稍候...")
            return

        self._log(f"[{name}] 执行中...", "#4dabf7")
        self._set_buttons_enabled(False)
        self.btn_disconnect.setEnabled(True)

        self.worker = CommandWorker(func)
        self.worker.progress.connect(lambda m: self._log(f"[{name}] {m}", "#888888"))
        self.worker.finished.connect(lambda s, r: self._on_command_finished(name, s, r, on_complete))
        self.worker.start()

    def _on_command_finished(self, name, success, result, on_complete=None):
        if success:
            self._log(f"[{name}] ✅ {result}", "#37b24d")
        else:
            self._log(f"[{name}] ❌ {result}", "#ff6b6b")

        self._set_buttons_enabled(self.serial_mgr.is_connected)
        if not self.serial_mgr.is_connected:
            self.btn_disconnect.setEnabled(False)

        if on_complete:
            on_complete(success, result)

    def _write_imei(self):
        imei = self.imei_input.text().strip()
        if not imei:
            QMessageBox.warning(self, "提示", "请输入IMEI号码！")
            return
        if len(imei) != 15 or not imei.isdigit():
            QMessageBox.warning(self, "提示", "IMEI必须为15位数字！")
            return
        if not self._check_factory_mode():
            return
        reply = QMessageBox.question(
            self, "写入确认",
            f"确认写入IMEI: {imei}？\n此操作不可轻易撤销！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(lambda: self.at_handler.write_imei(imei), "写入IMEI")

    def _write_mac(self):
        mac = self.mac_input.text().strip()
        if not mac:
            QMessageBox.warning(self, "提示", "请输入MAC地址！")
            return
        if not self._check_factory_mode():
            return
        reply = QMessageBox.question(
            self, "写入确认",
            f"确认写入MAC: {mac}？\n此操作不可轻易撤销！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(lambda: self.at_handler.write_mac(mac), "写入MAC")

    def _write_sn(self):
        sn = self.sn_input.text().strip()
        if not sn:
            QMessageBox.warning(self, "提示", "请输入SN！")
            return
        if not self._check_factory_mode():
            return
        reply = QMessageBox.question(
            self, "写入确认",
            f"确认写入SN: {sn}？\n此操作不可轻易撤销！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(lambda: self.at_handler.write_sn(sn), "写入SN")

    def _check_factory_mode(self):
        if not self.factory_mode:
            reply = QMessageBox.warning(
                self, "工厂模式未启用",
                "写入操作需要先启用工厂模式！\n是否现在启用？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.chk_factory.setChecked(True)
                return self.factory_mode
            return False
        return True

    def _query_band(self):
        idx = self.band_query_combo.currentIndex()
        if idx == 0:
            QMessageBox.information(self, "提示", "请先选择查询项！")
            return
        elif idx == 1:
            self._run_command(self.at_handler.query_band, "频段查询")
        elif idx == 2:
            self._run_command(self.at_handler.query_band, "支持频段查询")
        elif idx == 3:
            self._run_command(self.at_handler.query_network_info, "网络注册查询")

    def _lock_bands(self):
        selected = [name for name, cb in self.band_checks.items() if cb.isChecked()]
        if not selected:
            QMessageBox.warning(self, "提示", "请至少选择一个频段！")
            return

        reply = QMessageBox.question(
            self, "锁频确认",
            f"确认锁定频段: {', '.join(selected)}？\n\n"
            "⚠ 锁频可能导致断网！如需恢复请点击「清除锁频」。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(lambda: self.at_handler.lock_bands_by_names(selected), "锁定频段")

    def _lock_cell(self):
        band = self.cell_band_input.text().strip()
        arfcn = self.cell_arfcn_input.text().strip()
        pci = self.cell_pci_input.text().strip()

        if not band or not arfcn or not pci:
            QMessageBox.warning(self, "提示", "BAND/ARFCN/PCI不能为空！")
            return

        reply = QMessageBox.warning(
            self, "锁小区确认",
            f"确认锁定小区？\n\n"
            f"BAND: {band}\nARFCN: {arfcn}\nPCI: {pci}\n\n"
            "⚠ 锁小区会强制设备只接入指定基站，参数错误将导致断网！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(lambda: self.at_handler.lock_cell(band, arfcn, pci), "锁小区")

    def _send_custom_at(self):
        cmd = self.at_input.text().strip()
        if not cmd:
            QMessageBox.warning(self, "提示", "请输入AT指令！")
            return
        if not cmd.upper().startswith("AT"):
            reply = QMessageBox.question(
                self, "指令确认",
                f"指令 '{cmd}' 不是标准AT指令格式，确认发送？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.No:
                return

        wait = float(self.at_wait_spin.currentText())
        self._log(f"[AT发送] {cmd} (等待{wait}秒)", "#4dabf7")
        self._run_command(lambda: self.at_handler.send_custom_at(cmd, wait), f"AT: {cmd}")

    def _speed_test(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return
        self._run_command(self.at_handler.ping_test, "网络连通测试")

    def _copy_to_clipboard(self, text):
        if text:
            clipboard = QApplication.clipboard()
            clipboard.setText(text)
            self._log(f"已复制到剪贴板: {text}", "#4dabf7")

    def _query_and_display_iccid(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return
        self._run_command(self.at_handler.query_iccid, "ICCID查询",
                          on_complete=self._on_iccid_result)

    def _on_iccid_result(self, success, result):
        if success:
            self.iccid_display.setText(parse_at_value(result))

    def _query_wifi_info(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return
        self._run_command(self.at_handler.query_wifi_ssid, "WiFi名称查询",
                          on_complete=self._on_wifi_ssid_result)

    def _on_wifi_ssid_result(self, success, result):
        if success:
            self.wifi_ssid_display.setText(parse_at_value(result))
        self._run_command(self.at_handler.query_wifi_password, "WiFi密码查询",
                          on_complete=self._on_wifi_pwd_result)

    def _on_wifi_pwd_result(self, success, result):
        if success:
            self.wifi_pwd_display.setText(parse_at_value(result))

    def _query_all_device_info(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return
        self._log("[查询全部信息] 开始查询...", "#4dabf7")
        self._run_command(self.at_handler.query_device_info, "查询全部信息",
                          on_complete=self._on_all_device_info_result)

    def _on_all_device_info_result(self, success, result):
        if success and isinstance(result, dict):
            self.iccid_display.setText(parse_at_value(result.get("iccid", "")))
            self.wifi_ssid_display.setText(parse_at_value(result.get("wifi_ssid", "")))
            self.wifi_pwd_display.setText(parse_at_value(result.get("wifi_pwd", "")))
            self.imei_input.setText(parse_at_value(result.get("imei", "")))
            self.mac_input.setText(parse_at_value(result.get("mac", "")))
            self._log("✅ 全部信息已更新到界面", "#37b24d")

    def _query_all_codes(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return
        self._log("[查询三码] 开始查询...", "#4dabf7")
        self._run_command(self.at_handler.query_imei, "IMEI查询",
                          on_complete=lambda s, r: self.imei_input.setText(parse_at_value(r)) if s else None)
        self._run_command(self.at_handler.query_mac, "MAC查询",
                          on_complete=lambda s, r: self.mac_input.setText(parse_at_value(r)) if s else None)
        self._run_command(self.at_handler.query_sn, "SN查询",
                          on_complete=lambda s, r: self.sn_input.setText(parse_at_value(r)) if s else None)

    def _random_fill(self):
        imei = generate_random_imei()
        mac = generate_random_mac()
        sn = generate_random_sn()
        self.imei_input.setText(imei)
        self.mac_input.setText(mac)
        self.sn_input.setText(sn)
        self._log(f"已随机填充: IMEI={imei}, MAC={mac}, SN={sn}", "#4dabf7")

    def _one_click_new_device(self):
        if not self.serial_mgr.is_connected:
            QMessageBox.warning(self, "提示", "请先连接串口！")
            return

        imei = generate_random_imei()
        mac = generate_random_mac()
        sn = generate_random_sn()

        self.imei_input.setText(imei)
        self.mac_input.setText(mac)
        self.sn_input.setText(sn)

        reply = QMessageBox.warning(
            self, "⚠ 一键新机确认",
            f"即将写入以下随机参数到设备：\n\n"
            f"IMEI: {imei}\n"
            f"MAC:  {mac}\n"
            f"SN:   {sn}\n\n"
            f"⚠ 此操作将覆盖设备原有标识，不可轻易撤销！\n"
            f"需要工厂模式支持，如未启用将自动启用。\n\n"
            f"确认执行一键新机？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply != QMessageBox.Yes:
            return

        if not self.factory_mode:
            self.chk_factory.setChecked(True)
            if not self.factory_mode:
                QMessageBox.warning(self, "提示", "工厂模式启用失败，无法写入！")
                return

        self._log(f"[一键新机] 开始写入 IMEI={imei}", "#4dabf7")
        self._run_command(
            lambda: self.at_handler.write_imei(imei), "写入IMEI",
            on_complete=lambda s, r: self._on_new_device_step2(s, r, mac, sn)
        )

    def _on_new_device_step2(self, success, result, mac, sn):
        if not success:
            self._log(f"[一键新机] IMEI写入失败: {result}", "#ff6b6b")
            return
        self._log(f"[一键新机] IMEI写入成功，继续写入MAC...", "#4dabf7")
        self._run_command(
            lambda: self.at_handler.write_mac(mac), "写入MAC",
            on_complete=lambda s, r: self._on_new_device_step3(s, r, sn)
        )

    def _on_new_device_step3(self, success, result, sn):
        if not success:
            self._log(f"[一键新机] MAC写入失败: {result}", "#ff6b6b")
            return
        self._log(f"[一键新机] MAC写入成功，继续写入SN...", "#4dabf7")
        self._run_command(
            lambda: self.at_handler.write_sn(sn), "写入SN",
            on_complete=self._on_new_device_done
        )

    def _on_new_device_done(self, success, result):
        if success:
            self._log("✅ 一键新机完成！IMEI/MAC/SN已全部写入", "#37b24d")
            QMessageBox.information(self, "完成", "一键新机完成！\n\n请记得退出工厂模式并重启设备。")
        else:
            self._log(f"[一键新机] SN写入失败: {result}", "#ff6b6b")

    def _get_current_device_info(self):
        return {
            "IMEI": self.imei_input.text().strip(),
            "MAC": self.mac_input.text().strip(),
            "SN": self.sn_input.text().strip(),
            "ICCID": self.iccid_display.text().strip(),
            "WiFi_SSID": self.wifi_ssid_display.text().strip(),
            "WiFi_Password": self.wifi_pwd_display.text().strip(),
        }

    def _export_device_config(self):
        info = self._get_current_device_info()
        if not any(info.values()):
            QMessageBox.warning(self, "提示", "当前没有设备信息可导出！\n请先查询或生成设备信息。")
            return

        wifi_name = info.get("WiFi_SSID", "").strip()
        if not wifi_name:
            wifi_name = f"ASR_Device_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        default_filename = f"{wifi_name}.txt"
        save_dir = os.path.join(os.path.expanduser("~"), "Desktop")

        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出设备配置文件",
            os.path.join(save_dir, default_filename),
            "文本文件 (*.txt);;JSON文件 (*.json);;所有文件 (*.*)"
        )

        if not file_path:
            return

        try:
            if file_path.endswith('.json'):
                data = {
                    "device_config": info,
                    "export_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "tool": "ASR工具箱 v1.0"
                }
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)
            else:
                content = (
                    f"{'=' * 50}\n"
                    f"  ASR工具箱 - 设备配置信息\n"
                    f"  导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                    f"{'=' * 50}\n\n"
                    f"  WiFi名称:   {info['WiFi_SSID']}\n"
                    f"  WiFi密码:   {info['WiFi_Password']}\n\n"
                    f"{'─' * 50}\n"
                    f"  IMEI:       {info['IMEI']}\n"
                    f"  MAC:        {info['MAC']}\n"
                    f"  SN:         {info['SN']}\n"
                    f"  ICCID:      {info['ICCID']}\n"
                    f"{'─' * 50}\n\n"
                    f"  工具: ASR工具箱 v1.0\n"
                    f"{'=' * 50}\n"
                )
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)

            self._log(f"✅ 配置文件已导出: {file_path}", "#37b24d")
            QMessageBox.information(self, "导出成功", f"配置文件已保存到:\n{file_path}")
        except Exception as e:
            self._log(f"❌ 导出失败: {str(e)}", "#ff6b6b")
            QMessageBox.critical(self, "导出失败", f"保存文件时出错:\n{str(e)}")

    def _one_click_generate_and_export(self):
        info = self._get_current_device_info()

        if not info["IMEI"] or not info["MAC"] or not info["SN"]:
            imei = generate_random_imei()
            mac = generate_random_mac()
            sn = generate_random_sn()
            self.imei_input.setText(imei)
            self.mac_input.setText(mac)
            self.sn_input.setText(sn)
            info["IMEI"] = imei
            info["MAC"] = mac
            info["SN"] = sn
            self._log(f"已随机生成: IMEI={imei}, MAC={mac}, SN={sn}", "#4dabf7")

        if not info["ICCID"] and self.serial_mgr.is_connected:
            self._log("[一键导出] 正在查询ICCID...", "#4dabf7")
            ok, result = self.at_handler.query_iccid()
            if ok:
                val = parse_at_value(result)
                self.iccid_display.setText(val)
                info["ICCID"] = val

        if not info["WiFi_SSID"] and self.serial_mgr.is_connected:
            self._log("[一键导出] 正在查询WiFi信息...", "#4dabf7")
            ok, result = self.at_handler.query_wifi_ssid()
            if ok:
                val = parse_at_value(result)
                self.wifi_ssid_display.setText(val)
                info["WiFi_SSID"] = val
            ok, result = self.at_handler.query_wifi_password()
            if ok:
                val = parse_at_value(result)
                self.wifi_pwd_display.setText(val)
                info["WiFi_Password"] = val

        info = self._get_current_device_info()

        wifi_name = info.get("WiFi_SSID", "").strip()
        if not wifi_name:
            wifi_name = f"ASR_Device_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        save_dir = os.path.join(os.path.expanduser("~"), "Desktop")
        file_path = os.path.join(save_dir, f"{wifi_name}.txt")

        try:
            content = (
                f"{'=' * 50}\n"
                f"  ASR工具箱 - 设备配置信息\n"
                f"  导出时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
                f"{'=' * 50}\n\n"
                f"  WiFi名称:   {info['WiFi_SSID']}\n"
                f"  WiFi密码:   {info['WiFi_Password']}\n\n"
                f"{'─' * 50}\n"
                f"  IMEI:       {info['IMEI']}\n"
                f"  MAC:        {info['MAC']}\n"
                f"  SN:         {info['SN']}\n"
                f"  ICCID:      {info['ICCID']}\n"
                f"{'─' * 50}\n\n"
                f"  工具: ASR工具箱 v1.0\n"
                f"{'=' * 50}\n"
            )
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

            self._log(f"✅ 配置文件已导出: {file_path}", "#37b24d")
            QMessageBox.information(self, "导出成功", f"配置文件已保存到桌面:\n{file_path}")
        except Exception as e:
            self._log(f"❌ 自动导出失败: {str(e)}", "#ff6b6b")
            self._export_device_config()

    def _reboot_device(self):
        reply = QMessageBox.warning(
            self, "重启确认",
            "确认重启设备？\n重启过程中请勿断电！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self._run_command(self.at_handler.reboot, "重启设备")

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.close()
        elif event.key() == Qt.Key_F11:
            if self.isFullScreen():
                self.showNormal()
            else:
                self.showFullScreen()
        super().keyPressEvent(event)

    def closeEvent(self, event):
        if self.factory_mode:
            reply = QMessageBox.warning(
                self, "退出确认",
                "当前处于工厂模式！\n退出前建议先退出工厂模式，否则设备可能无法正常启动。\n\n确认退出？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.No:
                event.ignore()
                return

        if self.serial_mgr.is_connected:
            if self.factory_mode:
                self.at_handler.exit_factory_mode()
            self.serial_mgr.disconnect()

        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Microsoft YaHei", 14))

    window = ASRToolbox()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
