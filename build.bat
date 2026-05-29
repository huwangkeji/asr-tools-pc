@echo off
chcp 65001 >nul
echo ========================================
echo   ASR工具箱 - 打包为EXE
echo ========================================
echo.

echo [1/3] 检查依赖...
pip install -r requirements.txt
if errorlevel 1 (
    echo 依赖安装失败！
    pause
    exit /b 1
)

echo.
echo [2/3] 开始打包...
pyinstaller --noconfirm --onefile --windowed ^
    --name "ASR工具箱" ^
    --hidden-import=serial.tools.list_ports_windows ^
    main.py

if errorlevel 1 (
    echo 打包失败！
    pause
    exit /b 1
)

echo.
echo [3/3] 打包完成！
echo EXE文件位置: dist\ASR工具箱.exe
echo.
pause
