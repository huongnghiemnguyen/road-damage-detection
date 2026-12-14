@echo off
rem Chạy máy chủ Smart Road Eyes rồi mở http://smartroadeyes.localhost/
rem Lần đầu tự khởi tạo cơ sở dữ liệu và 3 tài khoản; mật khẩu ở server\instance\initial_passwords.txt
chcp 65001 >nul
set PYTHONIOENCODING=utf-8
cd /d "%~dp0"
python -m server run
pause
