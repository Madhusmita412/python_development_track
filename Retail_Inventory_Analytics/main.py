from ui.dashboard import Dashboard
from ui.login import LoginWindow


login = LoginWindow()

if login.run():
    app = Dashboard()
    app.run()
