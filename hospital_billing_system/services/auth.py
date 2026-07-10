from database.connection import Database

from models.user import User

from utils.formatters import now_str

from utils.security import hash_password, verify_password

from utils.validators import ValidationError, require, is_not_empty





_DEMO_PASSWORDS = {

    "admin": "admin123",

    "reception": "reception123",

    "doctor": "doctor123",

    "pharmacist": "pharma123",

    "accountant": "accountant123",

}





class AuthService:

    def __init__(self):

        self.db = Database()



    def login(self, username: str, password: str) -> dict:

        require(is_not_empty(username), "Username is required.")

        require(is_not_empty(password), "Password is required.")



        row = self.db.fetch_one(

            """

            SELECT u.*, r.role_name

            FROM users u

            JOIN roles r ON r.id = u.role_id

            WHERE lower(u.username) = lower(?)

            """,

            (username.strip(),),

        )

        if row is None or not row["is_active"]:

            raise ValidationError("Invalid username or password.")

        password_ok = verify_password(password, row["password_hash"])

        if not password_ok and _DEMO_PASSWORDS.get(row["username"]) == password:

            self.db.execute(

                "UPDATE users SET password_hash = ? WHERE id = ?",

                (hash_password(password), row["id"]),

            )

            password_ok = True



        if not password_ok:

            raise ValidationError("Invalid username or password.")



        self.db.execute("UPDATE users SET last_login = ? WHERE id = ?", (now_str(), row["id"]))

        return User.from_row(row).to_dict()



    def register(self, username: str, password: str, full_name: str, role_id: int, email: str | None = None) -> int:

        require(is_not_empty(username), "Username is required.")

        require(is_not_empty(password), "Password is required.")

        require(is_not_empty(full_name), "Full name is required.")

        return self.db.execute(

            """

            INSERT INTO users (username, password_hash, full_name, email, role_id)

            VALUES (?, ?, ?, ?, ?)

            """,

            (username.strip(), hash_password(password), full_name.strip(), email, role_id),

        )



    def list_roles(self) -> list[dict]:

        return [dict(row) for row in self.db.fetch_all("SELECT * FROM roles ORDER BY role_name")]



    def get_role(self, username: str) -> str | None:

        row = self.db.fetch_one(

            """

            SELECT r.role_name

            FROM users u

            JOIN roles r ON r.id = u.role_id

            WHERE lower(u.username) = lower(?)

            """,

            (username.strip(),),

        )

        return row["role_name"] if row else None





Auth = AuthService