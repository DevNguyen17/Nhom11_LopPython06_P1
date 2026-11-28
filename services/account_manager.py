"""AccountManager: tạo tài khoản, đăng nhập, đổi mật khẩu, phân quyền."""
import config
from models.account import Account
from services import validators as v
from services.storage import JsonStorage


class AuthError(Exception):
    """Lỗi đăng nhập hoặc phân quyền."""


class AccountManager:
    def __init__(self, storage: JsonStorage):
        self.storage = storage
        self.accounts = []
        self.reload()

    def reload(self) -> None:
        raw = self.storage.load()
        self.accounts = [Account.from_dict(d) for d in raw]
        if not self.accounts:
            self._create_default_admin()

    def _create_default_admin(self) -> None:
        admin = Account.create(config.DEFAULT_ADMIN_USERNAME,
                               config.DEFAULT_ADMIN_PASSWORD, config.ROLE_ADMIN)
        self.accounts.append(admin)
        self._save()

    def _save(self) -> None:
        self.storage.save([a.to_dict() for a in self.accounts])

    def find(self, username: str):
        key = (username or "").strip().lower()
        return next((a for a in self.accounts if a.username.lower() == key), None)

    # ---------- Đăng ký / đăng nhập ----------
    def register(self, username: str, password: str, confirm: str,
                 role: str = config.ROLE_USER) -> Account:
        username = v.validate_username(username)
        v.validate_password(password)
        if password != confirm:
            raise ValueError("Mật khẩu xác nhận không khớp")
        if self.find(username):
            raise ValueError(f"Tên đăng nhập '{username}' đã tồn tại")
        account = Account.create(username, password, role)
        self.accounts.append(account)
        self._save()
        return account

    def login(self, username: str, password: str) -> Account:
        if not (username or "").strip() or not password:
            raise AuthError("Vui lòng nhập tên đăng nhập và mật khẩu")
        account = self.find(username)
        # Cùng một thông báo cho cả hai trường hợp để không lộ tài khoản có tồn tại hay không
        if account is None or not account.check_password(password):
            raise AuthError("Tên đăng nhập hoặc mật khẩu không đúng")
        return account

    def change_password(self, username: str, old: str, new: str, confirm: str) -> None:
        account = self.find(username)
        if account is None or not account.check_password(old):
            raise AuthError("Mật khẩu hiện tại không đúng")
        v.validate_password(new)
        if new != confirm:
            raise ValueError("Mật khẩu xác nhận không khớp")
        if new == old:
            raise ValueError("Mật khẩu mới phải khác mật khẩu cũ")
        account.set_password(new)
        self._save()

    # ---------- Quản trị ----------
    def _admin_count(self) -> int:
        return sum(1 for a in self.accounts if a.is_admin)

    def set_role(self, username: str, role: str) -> None:
        account = self.find(username)
        if account is None:
            raise ValueError("Không tìm thấy tài khoản")
        if role not in (config.ROLE_ADMIN, config.ROLE_USER):
            raise ValueError("Vai trò không hợp lệ")
        if account.is_admin and role != config.ROLE_ADMIN and self._admin_count() <= 1:
            raise ValueError("Phải còn ít nhất một Quản trị viên")
        account.role = role
        self._save()

    def delete(self, username: str, current_user: str) -> None:
        account = self.find(username)
        if account is None:
            raise ValueError("Không tìm thấy tài khoản")
        if account.username.lower() == (current_user or "").lower():
            raise ValueError("Không thể tự xóa tài khoản đang đăng nhập")
        if account.is_admin and self._admin_count() <= 1:
            raise ValueError("Phải còn ít nhất một Quản trị viên")
        self.accounts.remove(account)
        self._save()
