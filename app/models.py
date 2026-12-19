"""Схемы и валидация бизнес-сущности Product."""
from dataclasses import dataclass, asdict


@dataclass
class Product:
    id: int
    name: str
    price: float
    category: str
    stock: int

    def to_dict(self) -> dict:
        return asdict(self)


def validate_product_payload(data: dict, partial: bool = False):
    errors = []
    cleaned = {}

    if "name" in data:
        name = data["name"]
        if not isinstance(name, str) or not name.strip():
            errors.append("name: должен быть непустой строкой")
        else:
            cleaned["name"] = name.strip()
    elif not partial:
        errors.append("name: обязательное поле")

    if "price" in data:
        price = data["price"]
        if not isinstance(price, (int, float)) or isinstance(price, bool):
            errors.append("price: должен быть числом")
        elif price <= 0:
            errors.append("price: должен быть > 0")
        else:
            cleaned["price"] = float(price)
    elif not partial:
        errors.append("price: обязательное поле")

    if "category" in data:
        category = data["category"]
        if not isinstance(category, str) or not category.strip():
            errors.append("category: должен быть непустой строкой")
        else:
            cleaned["category"] = category.strip()
    elif not partial:
        errors.append("category: обязательное поле")

    if "stock" in data:
        stock = data["stock"]
        if not isinstance(stock, int) or isinstance(stock, bool):
            errors.append("stock: должен быть целым числом")
        elif stock < 0:
            errors.append("stock: должен быть >= 0")
        else:
            cleaned["stock"] = stock
    elif not partial:
        errors.append("stock: обязательное поле")

    return cleaned, errors
