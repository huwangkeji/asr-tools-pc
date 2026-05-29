import serial
import serial.tools.list_ports
import threading
import time
from queue import Queue, Empty


class SerialManager:
    def __init__(self):
        self.serial_conn = None
        self.is_connected = False
        self.response_queue = Queue()
        self.read_thread = None
        self._stop_reading = threading.Event()
        self.baudrate = 115200
        self.timeout = 2

    @staticmethod
    def get_available_ports():
        ports = serial.tools.list_ports.comports()
        return [f"{port.device} - {port.description}" for port in ports]

    @staticmethod
    def get_port_name(port_str):
        if " - " in port_str:
            return port_str.split(" - ")[0]
        return port_str

    def connect(self, port_name, baudrate=115200):
        if self.is_connected:
            self.disconnect()

        try:
            port = self.get_port_name(port_name)
            self.baudrate = baudrate
            self.serial_conn = serial.Serial(
                port=port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            self.is_connected = True
            self._stop_reading.clear()
            self.read_thread = threading.Thread(target=self._read_loop, daemon=True)
            self.read_thread.start()
            return True, f"已连接 {port}"
        except serial.SerialException as e:
            self.is_connected = False
            return False, f"连接失败: {str(e)}"
        except Exception as e:
            self.is_connected = False
            return False, f"连接异常: {str(e)}"

    def disconnect(self):
        self._stop_reading.set()
        self.is_connected = False
        if self.read_thread and self.read_thread.is_alive():
            self.read_thread.join(timeout=3)
        if self.serial_conn and self.serial_conn.is_open:
            try:
                self.serial_conn.close()
            except Exception:
                pass
        self.serial_conn = None

    def _read_loop(self):
        buffer = ""
        while not self._stop_reading.is_set():
            try:
                if self.serial_conn and self.serial_conn.is_open:
                    if self.serial_conn.in_waiting > 0:
                        data = self.serial_conn.read(self.serial_conn.in_waiting)
                        buffer += data.decode('utf-8', errors='replace')
                        while '\n' in buffer:
                            line, buffer = buffer.split('\n', 1)
                            line = line.strip()
                            if line:
                                self.response_queue.put(line)
                    else:
                        time.sleep(0.05)
                else:
                    time.sleep(0.1)
            except Exception:
                time.sleep(0.1)

    def send_command(self, command, wait_time=1.0):
        if not self.is_connected or not self.serial_conn:
            return False, "串口未连接"

        while not self.response_queue.empty():
            self.response_queue.get_nowait()

        try:
            cmd = command.strip()
            if not cmd.endswith('\r\n'):
                cmd += '\r\n'
            self.serial_conn.write(cmd.encode('utf-8'))
            time.sleep(wait_time)

            responses = []
            while True:
                try:
                    line = self.response_queue.get(timeout=0.3)
                    responses.append(line)
                except Empty:
                    if responses:
                        break
                    time.sleep(0.2)

            result = '\n'.join(responses) if responses else "无响应"
            return True, result
        except serial.SerialException as e:
            return False, f"发送失败: {str(e)}"
        except Exception as e:
            return False, f"发送异常: {str(e)}"

    def send_command_raw(self, command, wait_time=1.0):
        if not self.is_connected or not self.serial_conn:
            return False, "串口未连接"

        while not self.response_queue.empty():
            self.response_queue.get_nowait()

        try:
            self.serial_conn.write(command.encode('utf-8'))
            time.sleep(wait_time)

            responses = []
            deadline = time.time() + wait_time + 1.0
            while time.time() < deadline:
                try:
                    line = self.response_queue.get(timeout=0.3)
                    responses.append(line)
                except Empty:
                    if responses:
                        break

            result = '\n'.join(responses) if responses else "无响应"
            return True, result
        except Exception as e:
            return False, f"发送异常: {str(e)}"

    def get_response(self, timeout=2.0):
        try:
            return self.response_queue.get(timeout=timeout)
        except Empty:
            return None
