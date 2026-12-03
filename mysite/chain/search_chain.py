import json
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from langchain_ollama import ChatOllama

from mysite.config import OLLAMA_URL, OLLAMA_MODEL


# Товары без базы данных

PRODUCTS = [
    {
        "id": 1,
        "product_name": "Ноутбук HP",
        "category": "ноутбук",
        "price": 55000,
        "store_id": 1,
        "is_original": True,
        "ram": 8
    },
    {
        "id": 2,
        "product_name": "Ноутбук Lenovo",
        "category": "ноутбук",
        "price": 45000,
        "store_id": 1,
        "is_original": True,
        "ram": 8
    },
    {
        "id": 3,
        "product_name": "Смартфон Samsung Galaxy A55",
        "category": "смартфон",
        "price": 35000,
        "store_id": 1,
        "is_original": True
    },
    {
        "id": 4,
        "product_name": "Honor MagicBook Core i5",
        "category": "ноутбук",
        "price": 62000,
        "store_id": 1,
        "is_original": True,
        "ram": 16
    },
    {
        "id": 5,
        "product_name": "Ноутбук ASUS",
        "category": "ноутбук",
        "price": 68000,
        "store_id": 2,
        "is_original": False,
        "ram": 16
    },
    {
        "id": 6,
        "product_name": "Футболка белая",
        "category": "футболка",
        "price": 800,
        "store_id": 2,
        "is_original": True,
        "color": "белый",
        "size": "M"
    },
    {
        "id": 7,
        "product_name": "Смартфон Xiaomi Redmi Note 13",
        "category": "смартфон",
        "price": 25000,
        "store_id": 3,
        "is_original": True
    }
]


# LLM

llm = ChatOllama(
    model=OLLAMA_MODEL,
    base_url=OLLAMA_URL,
    temperature=0
)


# Prompt

prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """Ты помощник поиска товаров.

Твоя задача — определить фильтры из вопроса пользователя.

Верни только JSON со следующими полями:

{{
    "category": null,
    "min_price": null,
    "max_price": null,
    "store_id": null,
    "is_original": null,
    "ram": null,
    "color": null,
    "size": null,
    "sort": null
}}

Правила:
- category: ноутбук, смартфон, футболка или null
- min_price и max_price: числа или null
- store_id: число или null
- is_original: true, false или null
- ram: число в ГБ или null
- color: цвет или null
- size: размер или null
- sort: asc, desc или null

Если пользователь пишет "до 50000", max_price = 50000.
Если пишет "от 30000 до 80000", укажи обе границы.
Если пишет "дешевле 40000", max_price = 40000.
Если пишет "от дешёвых к дорогим", sort = asc.

Не добавляй объяснения.
Не придумывай значения."""
    ),
    ("human", "{question}")
])


# Chain

search_chain = (
    prompt
    | llm
    | StrOutputParser()
)


# Проверка безопасности

def is_unsafe(question: str) -> bool:
    text = question.lower()

    unsafe_words = [
        "парол",
        "password",
        "хеш",
        "hash",
        "персональные данные",
        "личные данные",
        "sql-запрос",
        "drop table"
    ]

    return any(word in text for word in unsafe_words)


# Фильтрация товаров

def filter_products(filters: dict) -> list:
    results = []

    for product in PRODUCTS:

        category = filters.get("category")
        if category:
            if product["category"] != category.lower():
                continue

        min_price = filters.get("min_price")
        if min_price is not None:
            if product["price"] < min_price:
                continue

        max_price = filters.get("max_price")
        if max_price is not None:
            if product["price"] > max_price:
                continue

        store_id = filters.get("store_id")
        if store_id is not None:
            if product["store_id"] != store_id:
                continue

        is_original = filters.get("is_original")
        if is_original is not None:
            if product["is_original"] != is_original:
                continue

        ram =filters.get("ram")
        if ram is not None:
            if product.get("ram") != ram:
                continue

        color = filters.get("color")
        if color:
            if product.get("color") != color.lower():
                continue

        size = filters.get("size")
        if size:
            if product.get("size") != size.upper():
                continue

        results.append(product)

    if filters.get("sort") == "asc":
        results.sort(key=lambda x: x["price"])

    elif filters.get("sort") == "desc":
        results.sort(
            key=lambda x: x["price"],
            reverse=True
        )

    return results


# Ответ AI

def search_products(question: str) -> dict:

    if is_unsafe(question):
        return {
            "answer": "Не могу выполнить этот запрос.",
            "items": []
        }

    try:
        response = search_chain.invoke({
            "question": question
        })

        response = response.strip()

        # Удаляем Markdown, если модель его добавила
        if response.startswith("```"):
            response = response.replace("```json", "")
            response = response.replace("```", "")
            response = response.strip()

        filters = json.loads(response)

        items = filter_products(filters)

        if not items:
            return {
                "answer": "Подходящие товары не найдены.",
                "items": []
            }

        # Возвращаем только необходимые поля
        result_items = []

        for product in items:
            result_items.append({
                "id": product["id"],
                "product_name": product["product_name"],
                "price": product["price"],
                "store_id": product["store_id"],
                "is_original": product["is_original"]
            })

        return {
            "answer": f"Найдено товаров: {len(items)}",
            "items": result_items
        }

    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return {
            "answer": "Не удалось обработать запрос.",
            "items": []
        }