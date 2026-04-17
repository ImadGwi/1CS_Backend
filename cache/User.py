from datetime import datetime, UTC
from enum import Enum

from models.Users import (
    User,
    Student,
    Teacher,
    Admin,
    SuperAdmin,
    Company,
)
from core.redis import redis_client
from core.config import settings

class UserCache:
    PREFIX = "user"

    ROLE_CLASS_MAPPING = {
        "student": Student,
        "teacher": Teacher,
        "admin": Admin,
        "super_admin": SuperAdmin,
        "company": Company,
    }

    @staticmethod
    def normalize_value(value):
        if value is None:
            return None

        if isinstance(value, Enum):
            return value.value

        if isinstance(value, bool):
            return "1" if value else "0"

        if hasattr(value, "isoformat"):
            return value.isoformat()

        return value

    @classmethod
    def key(cls, user_id: int) -> str:
        return f"{cls.PREFIX}:{user_id}"

    @classmethod
    def serialize_user(cls, user: User) -> dict:
        user_dict = {}

        for column in user.__mapper__.columns:
            value = getattr(user, column.name)
            value = cls.normalize_value(value)

            # SKIP NONE VALUES
            if value is None:
                continue

            if isinstance(value, Enum):
                user_dict[column.name] = value.value
            elif hasattr(value, "isoformat"):
                user_dict[column.name] = value.isoformat()
            else:
                user_dict[column.name] = value

        user_dict["cached_at"] = datetime.now(UTC).isoformat()
        return user_dict

    @classmethod
    def deserialize_user(cls, data: dict) -> User:
        if not data:
            return None

        # restore datetime fields
        for field in ["createdAt", "updatedAt", "lastSeen"]:
            if data.get(field):
                data[field] = datetime.fromisoformat(data[field])

        if data.get("birthDate"):
            data["birthDate"] = datetime.fromisoformat(
                data["birthDate"]
            ).date()

        cached_at = data.pop("cached_at", None)

        role = data.get("role")
        if isinstance(role, Enum):
            role = role.value
        elif role is not None:
            role = str(role)

        user_class = cls.ROLE_CLASS_MAPPING.get(role, User)

        user = user_class(**data)
        user.cached_at = cached_at
        return user
    @classmethod
    async def set_user(cls, user: User):
        key = cls.key(user.id)

        try:
            data = cls.serialize_user(user)


            await redis_client.delete(key)
            await redis_client.hset(key, mapping=data)
            await redis_client.expire(key, settings.CACHE_TTL)

            print("CACHE OK:", key) 

        except Exception as e:
            print("CACHE ERROR:", e)
            raise

    @classmethod
    async def get_user(cls, user_id: int) -> User | None:
        key = cls.key(user_id)

        key_type = await redis_client.type(key)

        # old invalid cache structure
        if key_type not in ("hash", b"hash", "none", b"none"):
            await redis_client.delete(key)
            return None

        data = await redis_client.hgetall(key)

        if not data:
            return None

        print("READ CACHE:", key)
        print("TTL =", await redis_client.ttl(key))

        return cls.deserialize_user(data)

    @classmethod
    async def delete_user(cls, user_id: int):
        key = cls.key(user_id)
        print("DELETE CACHE:", key)
        await redis_client.delete(key)