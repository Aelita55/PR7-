"""Точка входа приложения."""
from flask import Flask
from flasgger import Swagger
from flask_jwt_extended import JWTManager

from .auth import auth_bp
from .routes import products_bp


def create_app() -> Flask:
    app = Flask(__name__)

    app.config["JWT_SECRET_KEY"] = "super-secret-change-in-prod"
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 1800
    JWTManager(app)

    swagger_config = {
        "headers": [],
        "specs": [
            {
                "endpoint": "apispec",
                "route": "/apispec.json",
                "rule_filter": lambda rule: True,
                "model_filter": lambda tag: True,
            }
        ],
        "static_url_path": "/flasgger_static",
        "swagger_ui": True,
        "specs_route": "/apidocs/",
    }
    swagger_template = {
        "info": {
            "title": "Business API — Products",
            "description": "REST API каталога товаров с JWT-аутентификацией",
            "version": "1.0.0",
        },
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "JWT: Bearer <token>",
            }
        },
    }
    Swagger(app, config=swagger_config, template=swagger_template)

    app.register_blueprint(auth_bp)
    app.register_blueprint(products_bp)

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, port=5000)
