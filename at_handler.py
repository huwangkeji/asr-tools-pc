import random
import re


def parse_at_value(response):
    if not response:
        return ""
    for line in response.split('\n'):
        line = line.strip()
        if not line or line.upper().startswith('AT') or line.upper() == 'OK' or line.startswith('^'):
            continue
        if ':' in line:
            value = line.split(':', 1)[1].strip().strip('"')
            if value and value.upper() != 'OK':
                return value
        elif line and not line.startswith('+') and not line.startswith('*') and not line.startswith('$'):
            if re.match(r'^[A-Za-z0-9:_\-/]+$', line) and len(line) > 3:
                return line
    return ""


def generate_random_imei():
    tac = random.choice(["8600", "8601", "8602", "8603", "8604", "8605", "8610", "8611", "8612", "8613", "8614", "8615", "8620", "8621", "8630", "8631", "8640", "8641", "8650", "8651"])
    body = tac + ''.join([str(random.randint(0, 9)) for _ in range(10)])
    digits = [int(d) for d in body]
    odd_sum = sum(digits[i] for i in range(0, 14, 2))
    even_digits = [digits[i] * 2 for i in range(1, 14, 2)]
    even_sum = sum(d // 10 + d % 10 for d in even_digits)
    check = (10 - (odd_sum + even_sum) % 10) % 10
    return body + str(check)


def generate_random_mac():
    oui = random.choice(["00:1A", "00:1B", "00:1C", "00:1E", "00:26", "02:00", "06:00", "0A:00", "0E:00", "12:00"])
    suffix = ':'.join([f'{random.randint(0, 255):02X}' for _ in range(2)])
    nic = ':'.join([f'{random.randint(0, 255):02X}' for _ in range(3)])
    return f"{oui}:{suffix}:{nic}"


def generate_random_sn(length=16):
    chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    prefix = random.choice(["SN", "ASR", "HW", "DV"])
    body = ''.join(random.choice(chars) for _ in range(length - len(prefix)))
    return prefix + body


class ATCommandHandler:
    def __init__(self, serial_manager):
        self.serial = serial_manager

    def _send(self, cmd, wait=1.0):
        return self.serial.send_command(cmd, wait)

    def _send_read(self, cmd, wait=1.5):
        return self.serial.send_command(cmd + "?", wait)

    # ===== 通用命令 =====
    def test_connection(self):
        return self._send("AT", 0.5)

    def restore_factory(self):
        return self._send("AT&F", 2.0)

    def save_settings(self):
        return self._send("AT&W", 1.5)

    def query_sysinfo(self):
        return self._send("AT^SYSINFO", 1.5)

    def query_my_sysinfo(self):
        return self._send("AT$MYSYSINFO", 1.5)

    def query_manufacturer(self):
        return self._send("AT+CGMI", 1.0)

    def query_model(self):
        return self._send("AT+CGMM", 1.0)

    def query_version(self):
        return self._send("AT+CGMR", 1.5)

    def query_hw_version(self):
        return self._send("AT^HVER", 1.5)

    def query_mifi_version(self):
        return self._send("AT+MIFIVER", 1.5)

    def query_wifi_version(self):
        return self._send("AT+WIFIVERSION", 1.5)

    def query_all_versions(self):
        results = {}
        ok, r = self._send("AT+CGMI", 1.0)
        results["manufacturer"] = r if ok else "查询失败"
        ok, r = self._send("AT+CGMM", 1.0)
        results["model"] = r if ok else "查询失败"
        ok, r = self._send("AT+CGMR", 1.5)
        results["sw_version"] = r if ok else "查询失败"
        ok, r = self._send("AT^HVER", 1.5)
        results["hw_version"] = r if ok else "查询失败"
        ok, r = self._send("AT+MIFIVER", 1.5)
        results["mifi_version"] = r if ok else "查询失败"
        ok, r = self._send("AT+WIFIVERSION", 1.5)
        results["wifi_version"] = r if ok else "查询失败"
        return True, results

    # ===== IMEI / 序列号 =====
    def query_imei(self):
        return self._send("AT+GSN", 1.0)

    def query_imei_alt(self):
        return self._send("AT*CGSN", 1.0)

    def query_imei_cgsn(self):
        return self._send("AT+CGSN", 1.0)

    def write_imei(self, imei):
        if not imei or len(imei) != 15 or not imei.isdigit():
            return False, "IMEI必须为15位数字"
        return self._send(f'AT+EGMR=1,7,"{imei}"', 2.0)

    def delete_imei(self):
        return self._send('AT+EGMR=0,7', 2.0)

    def query_mrd_imei(self):
        return self._send("AT*MRD_IMEI", 1.5)

    # ===== MAC地址 =====
    def query_mac(self):
        return self._send("AT+WIFITIMMAC?", 1.5)

    def write_mac(self, mac):
        mac_clean = mac.replace(":", "").replace("-", "").upper()
        if len(mac_clean) != 12:
            return False, "MAC地址必须为12位十六进制字符"
        mac_fmt = ":".join(mac_clean[i:i + 2] for i in range(0, 12, 2))
        return self._send(f'AT+WIFITIMMAC="{mac_fmt}"', 2.0)

    def delete_mac(self):
        return self._send('AT+WIFITIMMAC=""', 2.0)

    # ===== SN序列号 =====
    def query_sn(self):
        return self._send("AT+CGSN", 1.0)

    def write_sn(self, sn):
        if not sn:
            return False, "SN不能为空"
        return self._send(f'AT+CGSN={sn}', 2.0)

    def delete_sn(self):
        return self._send("AT+CGSN=0", 2.0)

    def query_second_sn(self):
        return self._send("AT*MRD_SECOND_SN", 1.5)

    # ===== ICCID =====
    def query_iccid(self):
        return self._send("AT+ICCID?", 1.5)

    def query_iccid_alt(self):
        return self._send("AT*ICCID?", 1.5)

    # ===== SIM卡 =====
    def query_pin_status(self):
        return self._send("AT+CPIN?", 1.0)

    def query_imsi(self):
        return self._send("AT+CIMI", 1.5)

    def query_sim_data(self):
        return self._send("AT+SIMDATA", 1.5)

    def query_sim_detect(self):
        return self._send("AT*SIMDETEC?", 1.0)

    # ===== WiFi =====
    def query_wifi_ssid(self):
        return self._send("AT+WIFIIIDRW?", 1.5)

    def write_wifi_ssid(self, ssid):
        if not ssid:
            return False, "WiFi名称不能为空"
        return self._send(f'AT+WIFIIIDRW="{ssid}"', 2.0)

    def query_wifi_password(self):
        return self._send("AT+MRD_WIFIPASWD?", 1.5)

    def query_wifi_key(self):
        return self._send("AT$MYGETKEY", 1.5)

    def query_wifi_status(self):
        return self._send("AT+WIFISTA?", 1.5)

    def query_wifi_cipher(self):
        return self._send("AT+WIFICIPHER?", 1.5)

    # ===== 网络与信号 =====
    def query_signal(self):
        return self._send("AT+CSQ", 1.0)

    def query_signal_extended(self):
        return self._send("AT+CESQ", 1.5)

    def query_rsrp(self):
        return self._send("AT+RSRP?", 1.5)

    def query_rsrq(self):
        return self._send("AT+RSRQ?", 1.5)

    def query_rscp(self):
        return self._send("AT+RSCP?", 1.5)

    def query_ecno(self):
        return self._send("AT+ECNO?", 1.5)

    def query_rssi(self):
        return self._send("AT+ZRSSI?", 1.5)

    def query_network_info(self):
        return self._send("AT+COPS?", 1.5)

    def query_asr_cops(self):
        return self._send("AT*ASRCOPS", 3.0)

    def query_net_reg(self):
        return self._send("AT+CREG?", 1.5)

    def query_eps_reg(self):
        return self._send("AT+CEREG?", 1.5)

    def query_gprs_reg(self):
        return self._send("AT+CGREG?", 1.5)

    def query_ps_attach(self):
        return self._send("AT+CGATT?", 1.5)

    # ===== 频段 =====
    def query_band_support(self):
        return self._send("AT*BANDSUPPORT", 2.0)

    def query_band(self):
        return self._send("AT+AOPSCFG?", 1.5)

    def lock_band(self, band_value):
        return self._send(f'AT+AOPSCFG="scancontrol",2,0,0,{band_value},0,0', 2.0)

    def clear_band_lock(self):
        return self._send('AT+AOPSCFG="scancontrol",2,0,0,0xFFFFFFFF,0xFFFFFFFF,0', 2.0)

    BAND_MAP = {
        "B1": 0x1,
        "B2": 0x2,
        "B3": 0x4,
        "B5": 0x10,
        "B7": 0x40,
        "B8": 0x80,
        "B20": 0x80000,
        "B28": 0x8000000,
        "B38": 0x20,
        "B40": 0x80,
        "B41": 0x100,
    }

    def lock_bands_by_names(self, band_names):
        value = 0
        for name in band_names:
            if name in self.BAND_MAP:
                value |= self.BAND_MAP[name]
        if value == 0:
            return False, "未选择任何频段"
        return self.lock_band(hex(value))

    # ===== 锁小区 =====
    def lock_cell(self, band, arfcn, pci):
        if not band or not arfcn or not pci:
            return False, "BAND/ARFCN/PCI不能为空"
        return self._send(f'AT+AOPSCFG="scancontrol",2,0,0,{band},{arfcn},{pci}', 2.0)

    def unlock_cell(self):
        return self._send('AT+AOPSCFG="scancontrol",2,0,0,0,0,0', 2.0)

    # ===== 设备控制 =====
    def enter_factory_mode(self):
        return self._send("AT+CFUN=0", 1.5)

    def exit_factory_mode(self):
        return self._send("AT+CFUN=1", 2.0)

    def reboot(self):
        return self._send("AT+CFUN=1,1", 1.0)

    def switch_sim(self, slot):
        if slot not in (1, 2):
            return False, "SIM卡槽号无效"
        return self._send(f"AT+CSIM=1,{slot}", 2.0)

    # ===== 电池 =====
    def query_battery(self):
        return self._send("AT+CBC", 1.0)

    def query_mifi_battery(self):
        return self._send("AT+MIFIBAT", 1.0)

    def query_battery_voltage(self):
        return self._send("AT+GETBATVOL", 1.0)

    # ===== PDP/数据 =====
    def query_ip(self):
        return self._send("AT+GETIP", 1.5)

    def query_pdp_addr(self):
        return self._send("AT+CGPADDR", 1.5)

    def query_pdp_context(self):
        return self._send("AT+CGDCONT?", 1.5)

    def ping_test(self):
        return self._send('AT$MYNETSRV=1,0,1,0,"www.baidu.com:80"', 5.0)

    # ===== 芯片/设备信息 =====
    def query_chip_uid(self):
        return self._send("AT+GETCHIPUID?", 1.5)

    def query_device_info(self):
        results = {}
        ok, r = self._send("AT+ICCID?", 1.5)
        results["iccid"] = r if ok else "查询失败"
        ok, r = self._send("AT+WIFIIIDRW?", 1.5)
        results["wifi_ssid"] = r if ok else "查询失败"
        ok, r = self._send("AT+MRD_WIFIPASWD?", 1.5)
        results["wifi_pwd"] = r if ok else "查询失败"
        ok, r = self._send("AT+GSN", 1.0)
        results["imei"] = r if ok else "查询失败"
        ok, r = self._send("AT+WIFITIMMAC?", 1.0)
        results["mac"] = r if ok else "查询失败"
        ok, r = self._send("AT+CSQ", 1.0)
        results["signal"] = r if ok else "查询失败"
        ok, r = self._send("AT+CBC", 1.0)
        results["battery"] = r if ok else "查询失败"
        return True, results

    # ===== 自定义AT =====
    def send_custom_at(self, command, wait=1.0):
        if not command.strip():
            return False, "指令不能为空"
        return self._send(command, wait)
