# Mô tả lớp (dùng cho mục "Thiết kế lớp" trong báo cáo)

## 1. Sơ đồ lớp (Mermaid - dán vào https://mermaid.live để xuất ảnh)
```mermaid
classDiagram
    class Vehicle {
        <<abstract>>
        -plate
        +calc_fee(minutes)* int
    }
    class Motorbike
    class Car
    class Bicycle
    Vehicle <|-- Motorbike
    Vehicle <|-- Car
    Vehicle <|-- Bicycle

    class ParkingSlot { +slot_id +zone +vehicle_type +status +is_free }
    class ParkingTicket { +ticket_id +plate +slot_id +time_in +time_out +fee +is_monthly +minutes_parked() }
    class MonthlyPass { +pass_id +plate +owner +phone +start_date +end_date +is_active() +extend() }
    class Account { +username +role +check_password() +set_password() }

    class JsonStorage { +load() +save() +backup() +restore_latest() }
    class ParkingManager { +check_in() +check_out() +search() +add_slot() +delete_slot() +summary() }
    class PassManager { +add() +update() +delete() +extend() +search() +expiring() }
    class AccountManager { +register() +login() +change_password() +set_role() +delete() }
    class WeatherDay { +day +temp_max +temp_min +rain_mm +code +is_rainy +description }
    class WeatherService { +download() +parse() +fetch_and_save() +load_cached() +advice() }
    class AppContext { +load() +backup_all() +restore_all() }

    ParkingManager --> ParkingSlot
    ParkingManager --> ParkingTicket
    ParkingManager ..> Vehicle : tính phí (đa hình)
    ParkingManager --> PassManager
    PassManager --> MonthlyPass
    AccountManager --> Account
    ParkingManager --> JsonStorage
    PassManager --> JsonStorage
    AccountManager --> JsonStorage
    AppContext o-- ParkingManager
    AppContext o-- PassManager
    AppContext o-- AccountManager
    AppContext o-- WeatherService
    WeatherService --> WeatherDay
    WeatherService --> JsonStorage
```

## 2. Bảng mô tả lớp

| Lớp | File | Vai trò | Thuộc tính chính | Phương thức chính |
|---|---|---|---|---|
| `Vehicle` (trừu tượng) | models/vehicle.py | Phương tiện | `_plate` | `calc_fee(minutes)` (trừu tượng) |
| `Motorbike`, `Car` | models/vehicle.py | Tính phí theo giờ, có trần ngày | `TYPE` | `calc_fee` (kế thừa `_HourlyVehicle`) |
| `Bicycle` | models/vehicle.py | Giá đồng hạng | `TYPE` | `calc_fee` (**ghi đè**) |
| `ParkingSlot` | models/slot.py | Ô đỗ | `slot_id`, `zone`, `vehicle_type`, `status` | `is_free`, `to_dict`, `from_dict` |
| `ParkingTicket` | models/ticket.py | Lượt gửi xe | `ticket_id`, `plate`, `slot_id`, `time_in`, `time_out`, `fee`, `is_monthly` | `is_open`, `minutes_parked`, `to_dict`, `from_dict` |
| `MonthlyPass` | models/monthly_pass.py | Vé tháng | `pass_id`, `plate`, `owner`, `phone`, `start_date`, `end_date` | `is_active`, `days_left`, `extend` |
| `Account` | models/account.py | Tài khoản | `username`, `role`, `_salt`, `_password_hash` | `check_password`, `set_password`, `is_admin` |
| `JsonStorage` | services/storage.py | Đọc/ghi/sao lưu JSON | `path`, `backup_dir` | `load`, `save`, `backup`, `restore_latest` |
| `ParkingManager` | services/parking_manager.py | **Lớp quản lý chính** | `slots`, `tickets` | `check_in`, `check_out`, `search`, CRUD ô, thống kê |
| `PassManager` | services/pass_manager.py | Quản lý vé tháng | `passes` | CRUD, `extend`, `search`, `expiring` |
| `AccountManager` | services/account_manager.py | Tài khoản, phân quyền | `accounts` | `register`, `login`, `change_password`, `set_role`, `delete` |
| `WeatherDay` | models/weather.py | Dự báo một ngày (từ API) | `day`, `temp_max`, `temp_min`, `rain_mm`, `code` | `is_rainy`, `is_hot`, `description`, `to_dict`, `from_dict` |
| `WeatherService` | services/weather_service.py | Gọi API Open-Meteo, làm sạch, lưu JSON | `storage` | `download`, `parse`, `save`, `load_cached`, `fetch_and_save`, `advice` |
| `AppContext` | services/app_context.py | Gom storage + manager | các manager | `load`, `backup_all`, `restore_all` |
| `SlotCanvas` | ui/slot_canvas.py | **Custom widget** (kế thừa `tk.Canvas`) | `selected` | `draw`, `redraw` |
| `DatePicker` | ui/widgets.py | **Custom widget** (kế thừa `ttk.Frame`) | 3 `Combobox` | `get`, `set` |
| `BarChart` | ui/tab_stats.py | **Custom widget** biểu đồ cột (kế thừa `tk.Canvas`) | `data` | `set_data`, `redraw` |
| `WeatherTab` | ui/tab_weather.py | Tab Thời tiết, gọi API ở luồng nền | | `start_update`, `refresh` |
| `LoginWindow`, `MainApp` | ui/ | Cửa sổ đăng nhập / chính | | |

## 3. Nội dung OOP đã vận dụng
- **Lớp trừu tượng** `Vehicle` + **kế thừa** (`Motorbike`, `Car`, `Bicycle`) + **đa hình** `calc_fee()` + **ghi đè** (`Bicycle`).
- **Đóng gói**: thuộc tính `_plate`, `_status`, `_password_hash`; `status` có property kiểm tra giá trị.
- **Factory** `create_vehicle()` chọn lớp theo loại xe.
- **Tách lớp**: dữ liệu (models), nghiệp vụ (services), lưu trữ (`JsonStorage`), giao diện (ui).
