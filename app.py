from flask import Flask, url_for
from routes.login import login_route
from routes.home import home_route


app = Flask(__name__)

app.register_blueprint(login_route)
app.register_blueprint(home_route)


if __name__ == "__main__":
    app.run(debug=True)
