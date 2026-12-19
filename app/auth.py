"""JWT-аутентификация."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token

auth_bp = Blueprint("auth", __name__)

USERS = {"admin": "secret"}


@auth_bp.route("/api/v1/auth/login", methods=["POST"])
def login():
    """
    Получение JWT-токена.
    ---
    tags:
      - Auth
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [username, password]
          properties:
            username:
              type: string
              example: admin
            password:
              type: string
              example: secret
    responses:
      200:
        description: Токен выдан
      401:
        description: Неверные учётные данные
    """
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if username in USERS and USERS[username] == password:
        token = create_access_token(identity=str(username))
        return jsonify(access_token=token), 200

    return jsonify(msg="Неверный логин или пароль"), 401
