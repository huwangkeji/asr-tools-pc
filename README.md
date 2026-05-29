# ASR工具箱 v1.0

> 4G/5G通信硬件底层调试 · 参数烧录 · 维修工具

**开发者：** 抖音@NCYXF ｜ B站@氢境

---

## 目录

- [功能概览](#功能概览)
- [界面说明](#界面说明)
- [AT指令参考](#at指令参考)
- [响应解析机制](#响应解析机制)
- [导出文件格式](#导出文件格式)
- [快捷键](#快捷键)
- [安装与运行](#安装与运行)
- [项目文件结构](#项目文件结构)
- [风险提示](#风险提示)
- [技术栈](#技术栈)
- [许可证](#许可证)

---

## 功能概览

ASR工具箱是一款针对ASR芯片通信硬件（4G/5G随身WiFi、CPE、工业模组、开发板）的底层调试工具，通过串口（COM端口）与设备进行AT指令交互，支持设备身份烧录、频段锁定、小区锁定、自定义AT调试等功能。

### 五大核心功能

| 模块 | 功能 |
|------|------|
| 设备身份与基础参数烧录 | IMEI/MAC/SN 三码查询、删除、写入；一键新机；随机填充 |
| 射频频段与网络锁控 | 频段查询、Band锁定（B1-B41）、清除锁频、信号/网络查询 |
| 锁小区专区 | BAND/ARFCN/PCI 精准锁定基站小区、解锁小区 |
| 底层AT指令交互 | 自定义AT命令发送、快捷指令（CSQ/CENG/COPS） |
| 设备系统状态控制 | 工厂模式开关、双卡切换、测速、重启 |

---

## 界面说明

### 整体布局

- **全屏自适应** — 启动后自动全屏显示，内容区与日志区 4:1 分割
- **标题栏** — 左侧显示软件名称和副标题，右侧显示开发者信息（抖音@NCYXF、B站@氢境）和连接状态
- **内容区** — 上方可滚动，包含所有功能模块
- **日志区** — 下方深色终端风格，实时显示通信记录

### 串口连接

- **选择端口** — 选择电脑识别到的COM端口
- **刷新串口** — 重新扫描可用端口
- **波特率** — 默认115200，支持9600/57600/230400/460800/921600
- **连接/断开** — 建立或断开串口通信

### 设备信息区

- **ICCID** — 查询SIM卡标识号（`AT+ICCID?`）
- **WiFi名称** — 查询当前WiFi SSID（`AT+WIFIIIDRW?`）
- **WiFi密码** — 查询当前WiFi密码（`AT+MRD_WIFIPASWD?`）
- **复制WiFi名/复制密码** — 一键复制到剪贴板
- **查询全部信息** — 一键查询ICCID + WiFi + IMEI + MAC + 信号 + 电池
- **导出配置文件** — 手动选择路径导出，支持TXT和JSON格式
- **一键生成并导出** — 自动生成随机三码、查询设备信息、以WiFi名称为文件名保存到桌面

### 三码读写区

| 操作 | IMEI | MAC | SN |
|------|------|-----|----|
| 查询 | `AT+GSN` | `AT+WIFITIMMAC?` | `AT+CGSN` |
| 写入 | `AT+EGMR=1,7,"IMEI"` | `AT+WIFITIMMAC="MAC"` | `AT+CGSN=SN` |
| 删除 | `AT+EGMR=0,7` | `AT+WIFITIMMAC=""` | `AT+CGSN=0` |

- **一键新机** — 随机生成IMEI（含Luhn校验）、MAC、SN，自动依次写入设备
- **随机填充** — 仅填充输入框，不写入设备
- **查询三码** — 批量查询并自动填入输入框（仅显示纯值，不含指令前缀）

> ⚠ 写入操作需要先启用**工厂模式**

### 射频频段与网络锁控

- **频段查询** — 查询当前锁定频段（`AT+AOPSCFG?`）、支持频段列表（`AT*BANDSUPPORT`）、网络注册状态
- **硬件锁** — 勾选B1/B2/B3/B5/B7/B8/B20/B28/B38/B40/B41，点击锁定
- **清除锁频** — 解除所有频段锁定
- **查询信号强度** — `AT+CSQ`
- **查询网络信息** — `AT+COPS?`

### 锁小区专区

| 参数 | 说明 |
|------|------|
| BAND | 频段号（如3） |
| ARFCN | 绝对频点号 |
| PCI | 物理小区标识 |

- **锁小区** — 精准锁定指定基站小区（`AT+AOPSCFG="scancontrol",2,0,0,BAND,ARFCN,PCI`）
- **解锁小区** — 解除小区锁定（`AT+AOPSCFG="scancontrol",2,0,0,0,0,0`）
- **查询小区信息** — `AT+CESQ` 扩展信号查询

### AT指令交互

- 输入任意AT指令发送，支持回车快捷发送
- 可调等待时间（0.5/1.0/1.5/2.0/3.0/5.0秒）
- 快捷按钮：CSQ（信号）、CENG（基站）、COPS（运营商）

### 设备控制

- **工厂模式** — 启用后可修改底层参数，修改完毕务必退出！
- **切卡1/切卡2** — 双SIM卡槽切换
- **测速网站** — 网络连通性测试（`AT$MYNETSRV=1,0,1,0,"www.baidu.com:80"`）
- **重启设备** — `AT+CFUN=1,1`

---

## AT指令参考

基于ASR芯片AT指令集，涵盖16大类：

| 类别 | 主要命令 |
|------|----------|
| 通用 | `AT` `AT&F` `AT&W` `+CGMI` `+CGMM` `+CGMR` `^HVER` `+MIFIVER` `+WIFIVERSION` |
| 网络信号 | `+CSQ` `+CESQ` `+RSRP` `+RSRQ` `+RSCP` `+ECNO` `+ZRSSI` `+COPS` `*ASRCOPS` `+CREG` `+CEREG` `+CGREG` `+CGATT` |
| SIM/UICC | `+CPIN` `+CIMI` `+SIMDATA` `*SIMDETEC` `+ICCID` `*ICCID` `*MRD_IMEI` |
| IMEI/安全 | `+GSN` `*CGSN` `+CGSN` `+EGMR` `*MRD_IMEI` `*MRD_SECOND_SN` `+GETCHIPUID` |
| WiFi | `+WIFISTA` `+WIFITIMMAC` `+WIFIIIDRW` `+WIFICIPHER` `+WIFIWPA2KEY` `+MRD_WIFIPASWD` `$MYGETKEY` |
| 频段 | `*BANDSUPPORT` `+AOPSCFG` |
| 电池电源 | `+CBC` `+MIFIBAT` `+GETBATVOL` `+CFUN` |
| PDP/数据 | `+CGDCONT` `+CGACT` `+CGPADDR` `+GETIP` `$MYNETSRV` `$MYNETOPEN` |
| 通话 | `ATD` `ATH` `ATA` `+CLCC` `+CHLD` `+CHUP` |
| SMS | `+CMGF` `+CMGS` `+CMGR` `+CMGL` `+CMGD` `+CSCA` |
| FTP | `+QFTPCFG` `+QFTPOPEN` `+QFTPGET` `+QFTPPUT` |
| 文件系统 | `*READFLASH` `+FSLOG` `+CSVM` `+REGRW` |
| 诊断调试 | `+FUNC` `+LOG` `+MTU` `+CTZU` `+CTZR` `+TEMPTEST` |
| 配置 | `+COMCFG` `+OPERCFG` `+AOPSCFG` `^SYSCFG` `^SYSCONFIG` |
| 电话簿 | `+CPBS` `+CPBR` `+CPBW` `+CNUM` |
| 厂商扩展 | `$MYSYSINFO` `$MYSETINFO` `$MYTYPE` `$MYFOTA` `$MYKEY` `$MYGETKEY` `+MASTERKEY` |

> 使用 `AT+CLAC` 可列出设备支持的所有可用AT命令

---

## 响应解析机制

查询AT指令后，设备返回的原始响应通常包含指令前缀，例如：

```
AT+CGSN
+CGSN: 868910077006550
OK
```

本工具内置 `parse_at_value()` 解析函数，自动提取冒号后的纯值，输入框仅显示结果：

| 原始响应 | 解析结果 |
|----------|----------|
| `+CGSN: 868910077006550` | `868910077006550` |
| `+WIFITIMMAC: A1:B2:C3:D4:E5:F6` | `A1:B2:C3:D4:E5:F6` |
| `+ICCID: 89860123456789012345` | `89860123456789012345` |
| `OK` | _(空)_ |

解析规则：
1. 逐行解析响应，跳过 `AT` 开头行、`OK`/`ok` 行、`^` 开头行
2. 遇到含 `:` 的行，提取冒号后的值并去除引号
3. 无有效值时返回空字符串

---

## 导出文件格式

### TXT格式

```
==================================================
  ASR工具箱 - 设备配置信息
  导出时间: 2026-05-29 22:00:00
==================================================

  WiFi名称:   MyWiFi_5G
  WiFi密码:   12345678

──────────────────────────────────────────────────
  IMEI:       860123456789012
  MAC:        00:1A:3B:4C:5D:6E
  SN:         ASR9A3B5C7D2E4F1
  ICCID:      89860123456789012345
──────────────────────────────────────────────────

  工具: ASR工具箱 v1.0
==================================================
```

### JSON格式

```json
{
    "device_config": {
        "IMEI": "860123456789012",
        "MAC": "00:1A:3B:4C:5D:6E",
        "SN": "ASR9A3B5C7D2E4F1",
        "ICCID": "89860123456789012345",
        "WiFi_SSID": "MyWiFi_5G",
        "WiFi_Password": "12345678"
    },
    "export_time": "2026-05-29 22:00:00",
    "tool": "ASR工具箱 v1.0"
}
```

---

## 快捷键

| 快捷键 | 功能 |
|--------|------|
| F11 | 全屏/窗口切换 |
| ESC | 退出全屏（非全屏时关闭窗口） |
| Enter | AT指令输入框内快捷发送 |

---

## 安装与运行

### 直接运行（需Python环境）

```bash
pip install -r requirements.txt
python main.py
```

### 打包为EXE

```bash
pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name "ASR工具箱" --hidden-import=serial.tools.list_ports_windows main.py
```

或直接双击 `build.bat` 一键打包。

生成的EXE位于 `dist/ASR工具箱.exe`，无需Python环境即可运行。

---

## 项目文件结构

```
ASR工具箱/
├── main.py              # 主窗口界面（全功能模块、事件处理、导出逻辑）
├── serial_manager.py    # 串口通信管理（连接/读写/异步监听/队列缓冲）
├── at_handler.py        # AT指令处理器（ASR芯片指令集、响应解析、随机生成）
├── styles.py            # UI样式表（柔和白主题、按钮配色、日志区深色终端）
├── requirements.txt     # Python依赖
├── build.bat            # 一键打包脚本
├── ASR工具箱.spec        # PyInstaller打包配置
└── dist/
    └── ASR工具箱.exe    # 打包后的可执行文件
```

### 模块说明

| 文件 | 职责 |
|------|------|
| `main.py` | 主窗口类 `ASRToolbox`，包含全部UI构建、信号连接、业务逻辑、导出功能 |
| `serial_manager.py` | 串口管理类 `SerialManager`，封装pyserial，提供连接/断开/发送/异步读取 |
| `at_handler.py` | AT指令处理类 `ATCommandHandler`，定义全部ASR指令方法；`parse_at_value()` 响应解析；`generate_random_imei/mac/sn()` 随机生成 |
| `styles.py` | QSS样式常量，柔和白主题（背景#f8f9fa、面板#ffffff、日志区#1e1e2e） |

---

## 风险提示

1. **工厂模式** — 修改完成后务必取消勾选工厂模式，否则设备开机可能无法进入Web管理后台
2. **锁频断网** — 锁频功能可能导致断网，如遇断网请点击「清除锁频」恢复
3. **三码写入** — 修改IMEI/MAC/SN属于底层操作，错误写入可能导致设备异常，请确保数据正确
4. **锁小区** — 参数填写错误将直接导致设备失去网络连接能力
5. **重启过程** — 重启设备时请勿断电
6. **断开保护** — 工厂模式下断开串口或关闭软件时，系统会弹出警告确认

---

## 技术栈

- **Python 3.11**
- **PyQt5** — GUI框架（QMainWindow / QSplitter / QThread异步）
- **pyserial** — 串口通信（COM端口 / USB转TTL）
- **PyInstaller** — 打包为独立EXE

---

## 许可证

本项目仅供学习和合法维修用途，请遵守当地法律法规，不得用于非法改串等违法行为。
