from flask import Flask
from flask_migrate import Migrate
from dotenv import load_dotenv
from flask_wtf.csrf import CSRFProtect


load_dotenv()

from .config import GeneralDevelopment
from .models import db
from .routes import main

app = Flask(
    __name__,
    template_folder="../templates",
    static_folder="../static"
)

app.config.from_object(GeneralDevelopment)
csrf = CSRFProtect(app)

db.init_app(app)
migrate = Migrate(app, db)

app.register_blueprint(main)

