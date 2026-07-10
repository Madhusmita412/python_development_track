"""
=========================================================
MediCore ERP - User & Role Models
=========================================================
Plain dataclasses over the `roles` and `users` tables. No ORM,
no database access here - just `from_row` to build an instance
from a sqlite3.Row and `to_dict` to hand UI-safe data outward.

Note: the RBAC *identity* type (which roles/permissions exist)
lives in utils.constants.Role/Permission. RoleRecord here is the
persisted row shape (id, description, stored permissions JSON) -
keeping the two separate avoids a name clash when a module needs
both the enum and the database row.
"""

import json
from dataclasses import dataclass
from typing import Any


@dataclass
class RoleRecord:
    id: int
    role_name: str
    description: str | None
    permissions: list[str]

    @classmethod
    def from_row(cls, row: Any) -> "RoleRecord":
        return cls(
            id=row["id"],
            role_name=row["role_name"],
            description=row["description"],
            permissions=json.loads(row["permissions"]) if row["permissions"] else [],
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "role_name": self.role_name,
            "description": self.description,
            "permissions": self.permissions,
        }


@dataclass
class User:
    id: int
    username: str
    password_hash: str
    full_name: str
    email: str | None
    role_id: int
    employee_id: int | None
    is_active: bool
    last_login: str | None
    created_at: str
    role_name: str | None = None  # populated when the query JOINs roles

    @classmethod
    def from_row(cls, row: Any) -> "User":
        row_keys = row.keys()
        return cls(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            full_name=row["full_name"],
            email=row["email"],
            role_id=row["role_id"],
            employee_id=row["employee_id"],
            is_active=bool(row["is_active"]),
            last_login=row["last_login"],
            created_at=row["created_at"],
            role_name=row["role_name"] if "role_name" in row_keys else None,
        )

    def to_dict(self) -> dict:
        """UI-safe representation - deliberately excludes password_hash."""
        return {
            "id": self.id,
            "username": self.username,
            "full_name": self.full_name,
            "email": self.email,
            "role_id": self.role_id,
            "employee_id": self.employee_id,
            "is_active": self.is_active,
            "last_login": self.last_login,
            "created_at": self.created_at,
            "role_name": self.role_name,
        }


if __name__ == "__main__":
    from database.connection import Database

    db = Database()
    row = db.fetch_one(
        """
        SELECT u.*, r.role_name
        FROM users u
        JOIN roles r ON r.id = u.role_id
        WHERE u.username = ?
        """,
        ("admin",),
    )
    user = User.from_row(row)
    assert user.username == "admin"
    assert user.role_name == "Administrator"
    assert "password_hash" not in user.to_dict()
    print("User model OK:", user.to_dict())

    role_row = db.fetch_one("SELECT * FROM roles WHERE role_name = ?", ("Pharmacist",))
    role = RoleRecord.from_row(role_row)
    assert "manage_pharmacy" in role.permissions
    print("RoleRecord model OK:", role.to_dict())
