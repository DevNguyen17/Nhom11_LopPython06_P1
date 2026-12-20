@echo off
REM Dong goi ung dung thanh file .exe (chay tren Windows, can Python da cai).
REM Ket qua: dist\QuanLyBaiDoXe.exe  (thu muc data/ se duoc tao canh file .exe khi chay)
chcp 65001 >nul
python -m pip install --upgrade pyinstaller
python -m PyInstaller --noconfirm --clean --onefile --windowed --name QuanLyBaiDoXe main.py
if errorlevel 1 (
  echo Dong goi that bai. Xem thong bao loi o tren.
  exit /b 1
)
echo.
echo Xong. File thuc thi: dist\QuanLyBaiDoXe.exe
pause
