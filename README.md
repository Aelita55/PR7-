# Практическая работа №7 — Разработка REST API

**Дисциплина:** «Проектирование и разработка бизнес-ориентированного программного обеспечения»    
**Тема:** Разработка REST API  

**Выполнила:** Ивин Аэлита, Б1123-38.03.05ба(1) 

**Вариант:** Б (Flask + Flask-JWT-Extended + flasgger + pytest)  

**Бизнес-сущность:** №3 «Товар / услуга (Product)»

---

## 1. Описание выбранной бизнес-сущности и обоснование полей

**Product (Товар/услуга)** — позиция каталога интернет-магазина. Сущность выбрана как наиболее наглядная для демонстрации CRUD: у неё есть строковые и числовые поля, а также естественные бизнес-ограничения (цена не может быть отрицательной, остаток не может быть меньше нуля).

| Поле | Тип | Обоснование |
|---|---|---|
| `id` | int | Уникальный идентификатор, присваивается сервером автоматически |
| `name` | str | Наименование позиции каталога; обязательное, непустое |
| `price` | float | Цена товара; бизнес-требование: строго больше 0 |
| `category` | str | Категория для группировки и фильтрации; непустая строка |
| `stock` | int | Остаток на складе; не может быть отрицательным |

Валидация полей реализована в `app/models.py` (функция `validate_product_payload`): при некорректных данных возвращается `400` со списком ошибок.

---

## 2. Таблица эндпоинтов

| Метод | Путь | Назначение | Требует аутентификации |
|---|---|---|---|
| POST | `/api/v1/auth/login` | Получение JWT по логину/паролю | Нет |
| GET | `/api/v1/products` | Список товаров (с пагинацией `skip`, `limit`) | Да |
| GET | `/api/v1/products/{id}` | Товар по идентификатору | Да |
| POST | `/api/v1/products` | Создание товара | Да |
| PUT | `/api/v1/products/{id}` | Полное обновление товара | Да |
| DELETE | `/api/v1/products/{id}` | Удаление товара | Да |

---

## 3. Фрагменты кода

### 3.1. Модель и валидация (`app/models.py`)

```python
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
```

### 3.2. JWT-логика (`app/auth.py`)

```python
auth_bp = Blueprint("auth", __name__)
USERS = {"admin": "secret"}


@auth_bp.route("/api/v1/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = data.get("username")
    password = data.get("password")

    if username in USERS and USERS[username] == password:
        token = create_access_token(identity=str(username))
        return jsonify(access_token=token), 200

    return jsonify(msg="Неверный логин или пароль"), 401
```

### 3.3. Защита эндпоинтов и CRUD (`app/routes.py`)

```python
@products_bp.route("/api/v1/products", methods=["GET"])
@jwt_required()
def list_products():
    skip = int(request.args.get("skip", 0))
    limit = int(request.args.get("limit", 10))
    items = [p.to_dict() for p in products_db[skip: skip + limit]]
    return jsonify(items), 200


@products_bp.route("/api/v1/products", methods=["POST"])
@jwt_required()
def create_product():
    global _next_id
    data = request.get_json(silent=True) or {}
    cleaned, errors = validate_product_payload(data, partial=False)
    if errors:
        return jsonify(msg="Ошибка валидации", errors=errors), 400

    product = Product(id=_next_id, **cleaned)
    _next_id += 1
    products_db.append(product)
    return jsonify(product.to_dict()), 201


@products_bp.route("/api/v1/products/<int:product_id>", methods=["DELETE"])
@jwt_required()
def delete_product(product_id: int):
    product = _find_product(product_id)
    if not product:
        return jsonify(msg="Товар не найден"), 404
    products_db.remove(product)
    return "", 204
```

> Защита реализована декоратором `@jwt_required()` из Flask-JWT-Extended: без заголовка `Authorization: Bearer <token>` возвращается `401`.

### 3.4. Точка входа и Swagger (`app/main.py`)

```python
app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "super-secret-change-in-prod"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = 1800
JWTManager(app)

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
```

---

## 4. Скриншоты Swagger UI

### 4.1. Общий список эндпоинтов
![Список эндпоинтов Swagger](screenshots/01_swagger_list.png)

### 4.2. Получение токена (`POST /api/v1/auth/login`, код 200)
![Ответ 200 с токеном](screenshots/02_login_token.png)

### 4.3. Список товаров — пустой (`GET /api/v1/products`, код 200)
![Ответ 200 пустой список](screenshots/03_list_empty.png)

### 4.4. Создание товара (`POST /api/v1/products`, код 201)
![Ответ 201](screenshots/04_create_product.png)

### 4.5. Удаление товара (`DELETE /api/v1/products/2`, код 204)
![Ответ 204](screenshots/05_delete_product.png)

### 4.6. Получение удалённого товара (`GET /api/v1/products/2`, код 404)
![Ответ 404](screenshots/06_get_404.png)

> После удаления товара повторный запрос возвращает `404 «Товар не найден»` — это подтверждает корректную обработку отсутствующих ресурсов.

### 4.7. Обновление удалённого товара (`PUT /api/v1/products/2`, код 404)
![Ответ 404](screenshots/07_put_404.png)

---

## 5. Результаты тестирования

Тесты написаны с использованием `pytest`. Покрыты сценарии: успешный и неуспешный логин, доступ без токена (401), доступ с токеном (200), создание (201), получение несуществующего ID (404), обновление, удаление, ошибка валидации (400).

Запуск:

```bash
pytest tests -v
```

Результат: **9 passed**.

![Вывод pytest -v](screenshots/08_pytest.png)

---

## 6. Вывод о соответствии API принципам REST

В ходе работы реализован REST API для бизнес-сущности «Товар/услуга» на стеке **Flask + Flask-JWT-Extended + flasgger + pytest**.

Соответствие принципам REST:
- **Клиент-серверная архитектура** — API не хранит состояние клиента.
- **Stateless** — аутентификация через JWT в заголовке `Authorization: Bearer`, сервер не хранит сессий.
- **Единообразие интерфейса** — ресурс `/api/v1/products`, стандартные HTTP-методы (GET, POST, PUT, DELETE), стандартные статус-коды (200, 201, 204, 400, 401, 404).
- **Кэшируемость** — GET-эндпоинты возвращают JSON.
- **Ресурсная модель** — `/api/v1/products` и `/api/v1/products/{id}`.

Документация OpenAPI доступна через Swagger UI (`/apidocs/`), включает все эндпоинты и схему безопасности Bearer. Написано 9 тестов pytest, все проходят.

**Достигнутые результаты:** реализованы все 5 CRUD-операций, работающая JWT-аутентификация, документация Swagger/OpenAPI, автоматические тесты (9 passed).

---

## 7. Запуск проекта

```bash
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
python -m app.main
```

Swagger UI: http://127.0.0.1:5000/apidocs/

Логин для Swagger Authorize:
- username: `admin`
- password: `secret`
- В поле Value: `Bearer <токен>`

Тесты:

```bash
pytest tests -v
```
