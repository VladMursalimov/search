from flask import Flask, render_template, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


# Функция для подключения к PostgreSQL
def get_db_connection():
    conn = psycopg2.connect(
        host='localhost',
        database='tenderhack',
        user='postgres',
        password='postgres',
        port=5432
    )
    return conn


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/search', methods=['POST'])
def search():
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Получаем параметры из формы - используем правильные имена полей
        query = request.form.get('query', '')
        ids_filter = request.form.get('ids', '')
        model_filter = request.form.get('modelFilter', '')  # ← исправлено
        country_filter = request.form.get('countryFilter', '')  # ← исправлено
        manufacturer_filter = request.form.get('manufacturerFilter', '')  # ← исправлено
        category_filter = request.form.get('categoryFilter', '')  # ← исправлено

        # Базовый запрос
        sql_query = """
        SELECT ste.ste_id as id, ste.name, ste.image_url, ste.attributes,
               models.name as model,
               countries.name as country,
               manufacturers.name as manufacturer,
               categories.name as category
        FROM ste
        LEFT JOIN models ON ste.model_id = models.id
        LEFT JOIN countries ON ste.country_id = countries.id
        LEFT JOIN manufacturers ON ste.manufacturer_id = manufacturers.id
        LEFT JOIN categories ON ste.category_id = categories.id
        WHERE 1=1
        """

        params = []

        # Фильтр по ID
        if ids_filter:
            id_list = [int(id.strip()) for id in ids_filter.split(',') if id.strip().isdigit()]
            if id_list:
                placeholders = ','.join(['%s'] * len(id_list))
                sql_query += f" AND ste.ste_id IN ({placeholders})"
                params.extend(id_list)

        # Фильтр по поисковому запросу
        if query:
            sql_query += " AND (ste.name ILIKE %s OR ste.attributes::text ILIKE %s)"
            params.extend([f'%{query}%', f'%{query}%'])

        # Фильтр по модели
        if model_filter:
            sql_query += " AND models.name ILIKE %s"
            params.append(f'%{model_filter}%')

        # Фильтр по стране
        if country_filter:
            sql_query += " AND countries.name ILIKE %s"
            params.append(f'%{country_filter}%')

        # Фильтр по производителю
        if manufacturer_filter:
            sql_query += " AND manufacturers.name ILIKE %s"
            params.append(f'%{manufacturer_filter}%')

        # Фильтр по категории
        if category_filter:
            sql_query += " AND categories.name ILIKE %s"
            params.append(f'%{category_filter}%')

        sql_query += " ORDER BY ste.ste_id LIMIT 100"

        print("SQL Query:", sql_query)  # Для отладки
        print("Params:", params)  # Для отладки

        cur.execute(sql_query, params)
        results = cur.fetchall()

        # Конвертируем RealDictRow в обычный dict
        results = [dict(row) for row in results]

        cur.close()
        conn.close()

        return jsonify(results)

    except Exception as e:
        print(f"Database error: {e}")
        # Возвращаем пустой результат в случае ошибки
        return jsonify([])


@app.route('/filter-options', methods=['GET'])
def filter_options():
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)

        # Получаем уникальные значения для фильтров из базы данных
        cur.execute("SELECT DISTINCT name FROM models ORDER BY name")
        models = [row['name'] for row in cur.fetchall()]

        cur.execute("SELECT DISTINCT name FROM countries ORDER BY name")
        countries = [row['name'] for row in cur.fetchall()]

        cur.execute("SELECT DISTINCT name FROM manufacturers ORDER BY name")
        manufacturers = [row['name'] for row in cur.fetchall()]

        cur.execute("SELECT DISTINCT name FROM categories ORDER BY name")
        categories = [row['name'] for row in cur.fetchall()]

        cur.close()
        conn.close()

        return jsonify({
            'models': models,
            'countries': countries,
            'manufacturers': manufacturers,
            'categories': categories
        })

    except Exception as e:
        print(f"Filter options error: {e}")
        # Возвращаем пустые списки в случае ошибки
        return jsonify({
            'models': [],
            'countries': [],
            'manufacturers': [],
            'categories': []
        })


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)