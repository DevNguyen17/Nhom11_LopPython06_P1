"""Điểm khởi động ứng dụng Quản lý bãi đỗ xe.

Chạy:            python main.py
Tạo lại dữ liệu: python main.py --reset-data
Thông tin môi trường: python main.py --info
"""
import argparse
import platform
import sys

import config

EXIT_OK, EXIT_BAD_PYTHON, EXIT_NO_TK, EXIT_DATA_ERROR, EXIT_FETCH_ERROR = 0, 1, 2, 3, 4


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=config.APP_NAME)
    parser.add_argument("--reset-data", action="store_true",
                        help="tạo lại dữ liệu mẫu (bản cũ được sao lưu trước)")
    parser.add_argument("--info", action="store_true", help="in thông tin môi trường rồi thoát")
    parser.add_argument("--fetch-weather", action="store_true",
                        help="lấy dự báo thời tiết từ API, lưu data/weather.json rồi thoát (không cần Tkinter)")
    return parser.parse_args(argv)


def print_info() -> None:
    print(f"{config.APP_NAME} {config.APP_VERSION}")
    print(f"Python  : {sys.version.split()[0]} ({platform.system()} {platform.release()})")
    print(f"Thư mục dữ liệu: {config.DATA_DIR}")


def fetch_weather_cli() -> int:
    """Chức năng Crawl/API chạy bằng dòng lệnh: dùng để kiểm tra và tạo dữ liệu mẫu."""
    from services.storage import StorageError
    from services.app_context import AppContext
    from services.weather_service import WeatherError
    try:
        ctx = AppContext()
        days, fetched, skipped = ctx.weather.fetch_and_save()
    except (WeatherError, StorageError) as e:
        print(f"Lỗi: {e}", file=sys.stderr)
        return EXIT_FETCH_ERROR
    print(f"Đã lưu {len(days)} ngày (bỏ {skipped}) vào {config.WEATHER_FILE} lúc {fetched}")
    for d in days:
        print(f"  {d.day:%d/%m/%Y}  {d.description:<16} {d.temp_max:>5.1f}°C  mưa {d.rain_mm:>5.1f} mm")
    return EXIT_OK


def main(argv=None) -> int:
    if sys.version_info < (3, 9):
        print("Cần Python 3.9 trở lên.", file=sys.stderr)
        return EXIT_BAD_PYTHON
    args = parse_args(argv)
    if args.info:
        print_info()
        return EXIT_OK
    if args.fetch_weather:
        return fetch_weather_cli()
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        print("Không tìm thấy Tkinter. Trên Linux hãy cài: sudo apt install python3-tk", file=sys.stderr)
        return EXIT_NO_TK

    from services.app_context import AppContext
    from services.storage import StorageError
    from ui.login_window import LoginWindow
    from ui.main_app import MainApp

    ctx = AppContext(auto_load=False)
    if args.reset_data:
        try:
            ctx.backup_all()
        except StorageError as e:
            print(f"[cảnh báo] {e}", file=sys.stderr)
        ctx.ensure_sample_data(force=True)

    try:
        ctx.load()
    except StorageError as first_error:
        root = tk.Tk()
        root.withdraw()
        answer = messagebox.askyesno(
            "Lỗi dữ liệu",
            f"{first_error}\n\nKhôi phục từ bản sao lưu gần nhất?", parent=root)
        recovered = False
        if answer:
            try:
                ctx.restore_files()
                ctx.load()
                recovered = True
            except StorageError as second_error:
                messagebox.showerror("Không khôi phục được", str(second_error), parent=root)
        root.destroy()
        if not recovered:
            return EXIT_DATA_ERROR

    while True:                         # vòng lặp: đăng nhập -> làm việc -> (đăng xuất) -> đăng nhập
        login = LoginWindow(ctx)
        login.mainloop()
        if login.account is None:
            break
        app = MainApp(ctx, login.account)
        app.mainloop()
        if not app.logged_out:
            break
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
