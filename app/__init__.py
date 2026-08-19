from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS

from config import Config


db = SQLAlchemy()


def create_app():
    app = Flask(__name__)

    app.config.from_object(Config)

    db.init_app(app)
    CORS(app)

    from app.routes.main import main
    from app.routes.auth import auth
    from app.routes.transactions import transactions
    from app.routes.dashboard import dashboard
    from app.routes.analytics import analytics
    from app.routes.monthly_analytics import monthly_analytics
    from app.routes.budgets import budgets

    app.register_blueprint(main)
    app.register_blueprint(auth)
    app.register_blueprint(transactions)
    app.register_blueprint(dashboard)
    app.register_blueprint(analytics)
    app.register_blueprint(monthly_analytics)
    app.register_blueprint(budgets)

    return app 