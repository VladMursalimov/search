import random
import json
from faker import Faker

fake = Faker('ru_RU')

# --- Имитация внешних таблиц ---
def generate_mock_reference_data():
    models = [{"id": i, "name": f"Модель_{fake.lexify('???')}{random.randint(100, 999)}"} for i in range(1, 11)]
    manufacturers = [{"id": i, "name": fake.company()} for i in range(1, 11)]
    countries = [{"id": i, "name": fake.country()} for i in range(1, 6)]
    categories = [{"id": i, "name": fake.word().capitalize()} for i in range(1, 8)]
    return models, manufacturers, countries, categories

MODELS, MANUFACTURERS, COUNTRIES, CATEGORIES = generate_mock_reference_data()

# --- Генерация данных для таблицы ste ---
def generate_mock_ste_data(num_records=1000):
    data = []
    for i in range(num_records):
        # Имитация card_id, model_id, manufacturer_id, country_id, category_id
        card_id = random.randint(1, 200) if random.random() > 0.1 else None # 10% NULL
        model_id = random.choice(MODELS)["id"] if random.random() > 0.15 else None # 15% NULL
        manufacturer_id = random.choice(MANUFACTURERS)["id"] if random.random() > 0.15 else None
        country_id = random.choice(COUNTRIES)["id"] if random.random() > 0.15 else None
        category_id = random.choice(CATEGORIES)["id"] if random.random() > 0.15 else None

        # Генерация случайных атрибутов
        num_attrs = random.randint(1, 5)
        attributes = {}
        for _ in range(num_attrs):
            attr_name = fake.word()
            attr_value = str(fake.random_int(1, 1000)) if random.random() > 0.5 else fake.word()
            attributes[attr_name] = attr_value

        record = {
            "ste_id": i + 1,
            "card_id": card_id,
            "name": fake.catch_phrase(),
            "image_url": f"https://via.placeholder.com/150?text=STE{i+1}" if random.random() > 0.2 else None,
            "model_id": model_id,
            "manufacturer_id": manufacturer_id,
            "country_id": country_id,
            "category_id": category_id,
            "attributes": attributes, # Это будет JSONB в реальной БД
        }
        data.append(record)
    print(data)
    return data

# --- Инициализация данных ---
MOCK_STE_TABLE = generate_mock_ste_data()

# --- Уникальные значения для фильтров из внешних таблиц ---
def get_unique_values_from_table(table, field_name):
    return sorted(list(set(item[field_name] for item in table)))

UNIQUE_MODEL_NAMES = get_unique_values_from_table(MODELS, "name")
UNIQUE_MANUFACTURER_NAMES = get_unique_values_from_table(MANUFACTURERS, "name")
UNIQUE_COUNTRY_NAMES = get_unique_values_from_table(COUNTRIES, "name")
UNIQUE_CATEGORY_NAMES = get_unique_values_from_table(CATEGORIES, "name")

# --- Функция поиска ---
def search_and_filter(search_term="", filters=None):
    """
    Фильтрует и ищет данные в таблице ste.
    :param search_term: Строка поиска по названию и атрибутам.
    :param filters: Словарь с фильтрами {'model': '...', 'country': '...', 'manufacturer': '...', 'category': '...'}
    :return: Список найденных записей.
    """
    results = MOCK_STE_TABLE

    # Применение поискового термина
    if search_term:
        search_term_lower = search_term.lower()
        filtered_results = []
        for item in results:
            # Поиск по name
            if search_term_lower in item["name"].lower():
                filtered_results.append(item)
                continue # Если нашли в name, идем к следующему item

            # Поиск по атрибутам (ключи и значения)
            found_in_attrs = False
            for key, value in item["attributes"].items():
                if search_term_lower in key.lower() or search_term_lower in str(value).lower():
                    found_in_attrs = True
                    break
            if found_in_attrs:
                filtered_results.append(item)

        results = filtered_results

    # Применение фильтров
    if filters:
        for key, value in filters.items():
            if value: # Проверяем, что фильтр не пуст
                if key == 'model':
                    model_id_to_filter = next((m["id"] for m in MODELS if m["name"] == value), None)
                    results = [item for item in results if item.get("model_id") == model_id_to_filter]
                elif key == 'country':
                    country_id_to_filter = next((c["id"] for c in COUNTRIES if c["name"] == value), None)
                    results = [item for item in results if item.get("country_id") == country_id_to_filter]
                elif key == 'manufacturer':
                    manufacturer_id_to_filter = next((m["id"] for m in MANUFACTURERS if m["name"] == value), None)
                    results = [item for item in results if item.get("manufacturer_id") == manufacturer_id_to_filter]
                elif key == 'category':
                    category_id_to_filter = next((cat["id"] for cat in CATEGORIES if cat["name"] == value), None)
                    results = [item for item in results if item.get("category_id") == category_id_to_filter]

    # Добавляем связанные данные для отображения
    final_results = []
    for item in results:
        # Ищем связанные названия
        model_name = next((m["name"] for m in MODELS if m["id"] == item["model_id"]), None)
        manufacturer_name = next((m["name"] for m in MANUFACTURERS if m["id"] == item["manufacturer_id"]), None)
        country_name = next((c["name"] for c in COUNTRIES if c["id"] == item["country_id"]), None)
        category_name = next((cat["name"] for cat in CATEGORIES if cat["id"] == item["category_id"]), None)

        final_item = item.copy()
        final_item["model_name"] = model_name
        final_item["manufacturer_name"] = manufacturer_name
        final_item["country_name"] = country_name
        final_item["category_name"] = category_name
        final_results.append(final_item)

    return final_results
