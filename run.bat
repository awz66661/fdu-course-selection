@echo off
echo 复旦大学研究生抢课程序
echo ========================
echo.

REM 检查Python是否安装
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo 错误：未检测到Python，请先安装Python 3.10或更高版本
    pause
    exit /b 1
)

REM 检查配置文件是否存在
if not exist "config.json" (
    echo 错误：未找到config.json配置文件
    echo 请确保config.json文件与程序文件在同一目录下
    pause
    exit /b 1
)

REM 运行程序
echo 正在启动抢课程序...
python course_improved.py

echo.
echo 程序已结束
pause