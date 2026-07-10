import json
from pathlib import Path


class Auth:

    def __init__(self):

        users_file = Path(__file__).resolve().parent.parent / "data" / "users.json"

        with open(users_file, "r") as file:
            self.users = json.load(file)

    def login(self, username, password):

        for user in self.users:

            if (
                user["username"] == username
                and
                user["password"] == password
            ):
                return True

        return False