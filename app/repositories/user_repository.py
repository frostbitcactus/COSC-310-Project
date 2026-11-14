import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from app.schemas.users import StoredUser


class UserEmailTaken(ValueError):
    pass


class UserRepository:
    _write_lock = Lock()

    def __init__(self, path):
        self.path = Path(path)

    def _read_users(self) -> list[StoredUser]:
        if not self.path.exists():
            return []

        with self.path.open(encoding="utf-8") as file:
            records = json.load(file)

        if not isinstance(records, list):
            raise ValueError("User data must be a JSON list")

        users = [StoredUser(**record) for record in records]
        if len({user.id for user in users}) != len(users):
            raise ValueError("Stored user IDs must be unique")
        if len({user.email for user in users}) != len(users):
            raise ValueError("Stored user emails must be unique")
        return users

    def _save_users(self, users: list[StoredUser]) -> None:
        temporary_path = None
        try:
            with NamedTemporaryFile(mode="w", encoding="utf-8", dir=self.path.parent,
                                    suffix=".tmp", delete=False) as file:
                temporary_path = Path(file.name)
                json.dump([user.model_dump(mode="json") for user in users], file, indent=4)
                file.write("\n")
            temporary_path.replace(self.path)
        finally:
            if temporary_path is not None:
                temporary_path.unlink(missing_ok=True)

    def get_all(self) -> list[StoredUser]:
        return self._read_users()

    def get_by_id(self, user_id: str) -> StoredUser | None:
        return next((user for user in self._read_users() if user.id == user_id), None)

    def get_by_email(self, email: str) -> StoredUser | None:
        email = email.strip().lower()
        return next((user for user in self._read_users() if user.email == email), None)

    def create_user(self, user: StoredUser) -> StoredUser:
        with self._write_lock:
            users = self._read_users()
            if any(existing.id == user.id for existing in users):
                raise ValueError("User ID already exists")
            if any(existing.email == user.email for existing in users):
                raise UserEmailTaken(user.email)
            users.append(user)
            self._save_users(users)
            return user

    def update_user(self, user_id: str, changes: dict) -> StoredUser | None:
        if "id" in changes:
            raise ValueError("User IDs cannot be changed")

        with self._write_lock:
            users = self._read_users()
            for index, user in enumerate(users):
                if user.id != user_id:
                    continue
                updated = StoredUser(**{**user.model_dump(), **changes})
                if any(other.email == updated.email for other in users if other.id != user_id):
                    raise UserEmailTaken(updated.email)
                users[index] = updated
                self._save_users(users)
                return updated
            return None

    def deactivate_user(self, user_id: str) -> StoredUser | None:
        return self.update_user(user_id, {"active": False})
