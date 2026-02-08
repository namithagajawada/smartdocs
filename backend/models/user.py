import bcrypt
from datetime import datetime
from bson import ObjectId

class User:
    def __init__(self, email, password=None, name=""):
        self._id = None
        self.email = email
        self.name = name
        self.created_at = datetime.utcnow()

        if password:
            self.password_hash = self.hash_password(password)
        else:
            self.password_hash = None

    @staticmethod
    def hash_password(password: str) -> str:
        return bcrypt.hashpw(
            password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        return bcrypt.checkpw(
            password.encode("utf-8"),
            password_hash.encode("utf-8")
        )

    def to_dict(self):
        return {
            "id": str(self._id) if self._id else None,
            "email": self.email,
            "name": self.name,
            "created_at": self.created_at.isoformat()
        }

    @staticmethod
    def from_dict(data: dict):
        user = User(
            email=data.get("email"),
            name=data.get("name", "")
        )
        user._id = data.get("_id")
        user.password_hash = data.get("password_hash")
        user.created_at = data.get("created_at", datetime.utcnow())
        return user
