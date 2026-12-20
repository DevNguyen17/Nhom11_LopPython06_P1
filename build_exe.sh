#!/bin/sh
# Đóng gói ứng dụng bằng PyInstaller (Linux/macOS). Kết quả: dist/QuanLyBaiDoXe
set -e
python3 -m pip install --upgrade pyinstaller
python3 -m PyInstaller --noconfirm --clean --onefile --windowed --name QuanLyBaiDoXe main.py
echo "Xong. File thực thi: dist/QuanLyBaiDoXe"
