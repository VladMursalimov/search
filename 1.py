from flask import Flask, render_template, request, jsonify
from data_generator import search_and_filter, UNIQUE_MODEL_NAMES, UNIQUE_COUNTRY_NAMES, UNIQUE_MANUFACTURER_NAMES, UNIQUE_CATEGORY_NAMES

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/ap/search', methods=['POST'])
def api_search():
    data = request.get_json()
    query = data.get('query', '').strip()
    filters = data.get('filters', {})
    print(query)

    results = search_and_filter(search_term=query, filters=filters)
    print(results)
    # Возвращаем только нужные поля для отображения
    formatted_results = []
    for item in results:
        formatted_item = {
            "id": item["ste_id"],
            "name": item["name"],
            "model": item["model_name"], # Используем имя, а не ID
            "country_of_origin": item["country_name"],
            "manufacturer": item["manufacturer_name"],
            "category": item["category_name"],
            "attributes": item["attributes"], # Включаем атрибуты, если нужно отображать
            "image_url": item["image_url"],
            "card_id": item["card_id"]
        }
        formatted_results.append(formatted_item)

    return jsonify({"results": formatted_results})

@app.route('/filters', methods=['GET'])
def api_filters():
    """API endpoint для получения уникальных значений фильтров."""
    return jsonify({
        "models": UNIQUE_MODEL_NAMES,
        "countries": UNIQUE_COUNTRY_NAMES,
        "manufacturers": UNIQUE_MANUFACTURER_NAMES,
        "categories": UNIQUE_CATEGORY_NAMES
    })

if __name__ == '__main__':
    app.run(debug=True)
