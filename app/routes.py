"""CRUD-эндпоинты для Product."""
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required

from .models import Product, validate_product_payload

products_bp = Blueprint("products", __name__)

products_db = []
_next_id = 1


def _find_product(product_id: int):
    return next((p for p in products_db if p.id == product_id), None)


@products_bp.route("/api/v1/products", methods=["GET"])
@jwt_required()
def list_products():
    """
    Список товаров с пагинацией.
    ---
    tags:
      - Products
    security:
      - Bearer: []
    parameters:
      - in: query
        name: skip
        type: integer
        default: 0
      - in: query
        name: limit
        type: integer
        default: 10
    responses:
      200:
        description: Список товаров
      401:
        description: Не авторизован
    """
    skip = int(request.args.get("skip", 0))
    limit = int(request.args.get("limit", 10))
    items = [p.to_dict() for p in products_db[skip: skip + limit]]
    return jsonify(items), 200


@products_bp.route("/api/v1/products/<int:product_id>", methods=["GET"])
@jwt_required()
def get_product(product_id: int):
    """
    Получение товара по ID.
    ---
    tags:
      - Products
    security:
      - Bearer: []
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
    responses:
      200:
        description: Товар найден
      404:
        description: Товар не найден
    """
    product = _find_product(product_id)
    if not product:
        return jsonify(msg="Товар не найден"), 404
    return jsonify(product.to_dict()), 200


@products_bp.route("/api/v1/products", methods=["POST"])
@jwt_required()
def create_product():
    """
    Создание товара.
    ---
    tags:
      - Products
    security:
      - Bearer: []
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [name, price, category, stock]
          properties:
            name:
              type: string
              example: Ноутбук
            price:
              type: number
              example: 79999.99
            category:
              type: string
              example: Электроника
            stock:
              type: integer
              example: 15
    responses:
      201:
        description: Товар создан
      400:
        description: Ошибка валидации
    """
    global _next_id
    data = request.get_json(silent=True) or {}
    cleaned, errors = validate_product_payload(data, partial=False)
    if errors:
        return jsonify(msg="Ошибка валидации", errors=errors), 400

    product = Product(id=_next_id, **cleaned)
    _next_id += 1
    products_db.append(product)
    return jsonify(product.to_dict()), 201


@products_bp.route("/api/v1/products/<int:product_id>", methods=["PUT"])
@jwt_required()
def update_product(product_id: int):
    """
    Полное обновление товара.
    ---
    tags:
      - Products
    security:
      - Bearer: []
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
      - in: body
        name: body
        required: true
        schema:
          type: object
          required: [name, price, category, stock]
          properties:
            name:
              type: string
            price:
              type: number
            category:
              type: string
            stock:
              type: integer
    responses:
      200:
        description: Товар обновлён
      400:
        description: Ошибка валидации
      404:
        description: Товар не найден
    """
    product = _find_product(product_id)
    if not product:
        return jsonify(msg="Товар не найден"), 404

    data = request.get_json(silent=True) or {}
    cleaned, errors = validate_product_payload(data, partial=False)
    if errors:
        return jsonify(msg="Ошибка валидации", errors=errors), 400

    product.name = cleaned["name"]
    product.price = cleaned["price"]
    product.category = cleaned["category"]
    product.stock = cleaned["stock"]
    return jsonify(product.to_dict()), 200


@products_bp.route("/api/v1/products/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id: int):
    """
    Удаление товара.
    ---
    tags:
      - Products
    security:
      - Bearer: []
    parameters:
      - in: path
        name: product_id
        type: integer
        required: true
    responses:
      204:
        description: Товар удалён
      404:
        description: Товар не найден
    """
    product = _find_product(product_id)
    if not product:
        return jsonify(msg="Товар не найден"), 404
    products_db.remove(product)
    return "", 204
