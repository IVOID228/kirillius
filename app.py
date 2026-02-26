from flask import Flask, render_template, request, redirect, url_for, jsonify
import pymysql
from pymysql.cursors import DictCursor
app = Flask(__name__,
            template_folder="website",
            static_folder="website/css")

def get_db():
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='145605125_Tebaw',
            database='my_site',
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        print("✅ Подключение к БД успешно!")
        return connection
    except pymysql.Error as e:
        print(f"Ошибка {e}")
        return None

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/admin')
def admin_panel():
    conn = get_db()
    if not conn:
        return "Ошибка подключения к БД"
    
    try:
        with conn.cursor() as cursor:
            # ПРОСТОЙ запрос без DATE_FORMAT
            cursor.execute("SELECT id, name, email, created_at FROM users ORDER BY id DESC")
            users = cursor.fetchall()
            
            # Получаем количество
            cursor.execute("SELECT COUNT(*) as total FROM users")
            result = cursor.fetchone()
            total_users = result['total'] if result else 0
            
    except Exception as e:
        print(f"Ошибка: {e}")
        return f"Ошибка при получении данных: {e}"
    finally:
        conn.close()
    
    return render_template('admin.html', users=users, total_users=total_users)

@app.route('/admin/delete_user/<int:user_id>')
def delete_user(user_id):
    conn = get_db()
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))
                conn.commit()
        except Exception as e:
            print(e)
        finally:
            conn.close()
    return redirect('/admin')

@app.route('/admin/add', methods=['POST'])
def add_user():
    conn = get_db()
    if conn:
        try:
            name = request.form['name']
            email = request.form['email']
            
            with conn.cursor() as cursor:
                cursor.execute(
                    "INSERT INTO users (name, email) VALUES (%s, %s)",
                    (name, email)
                )
                conn.commit()
                print(f"✅ Добавлен пользователь: {name}, {email}")
        except Exception as e:
            print(f"❌ Ошибка добавления: {e}")
        finally:
            conn.close()
    return redirect('/admin')

@app.route('/admin/edit/<int:user_id>')
def edit_user_form(user_id):
    conn = get_db()
    
    with conn.cursor() as cursor:
        cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
        user = cursor.fetchone()
    
    conn.close()
    
    if not user:
        return "Пользователь не найден"
    
    # Простая HTML форма прямо здесь
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Редактировать пользователя</title>
        <link rel="stylesheet" type="text/css" href="/static/admin.css">
    </head>
    <body class="main">
        <div style="max-width: 500px; margin: 50px auto; padding: 30px; background: white; border-radius: 10px;">
            <h2>Редактировать пользователя</h2>
            <form action="/admin/update/{user_id}" method="POST">
                <div style="margin-bottom: 15px;">
                    <label>Имя:</label>
                    <input type="text" name="name" value="{user['name']}" required 
                           style="width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ddd; border-radius: 5px;">
                </div>
                <div style="margin-bottom: 15px;">
                    <label>Email:</label>
                    <input type="email" name="email" value="{user['email']}" required
                           style="width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ddd; border-radius: 5px;">
                </div>
                <button type="submit" class="admin_button">Сохранить</button>
                <a href="/admin" class="admin_button" style="background: #666;">Отмена</a>
            </form>
        </div>
    </body>
    </html>
    """


@app.route('/catalog')
def catalog():
    conn = get_db()
    if not conn:
        return "Ошибка подключения бд!"
    try:
        sql = "SELECT catalog_name, description, date, location, status, participants FROM catalogs"
        with conn.cursor() as cursor:
            cursor.execute(sql)
            events = cursor.fetchall()

        for event in events:
            if event['date']:
                event['date_str'] = event['date'].strftime('%d.%m.%Y')
    except:
        return "Ошибка"
    finally:
        conn.close()
    return render_template("catalog.html",events=events)





@app.route('/index_light')
def index_light():
    return render_template('index_light.html')

@app.route('/login')
def login():
    return render_template('login.html')

@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/register/add', methods=['POST'])
def register_add():
    try:
        email = request.form['email']
        name = request.form['name']
        surname = request.form['surname']
        birth_date = request.form.get('birth_date')
        phone = request.form.get('phone')
        password = request.form['password']
        password_confirm = request.form['password_confirm']
        if password != password_confirm:
            return "Пароли не совпадают!"
        conn = get_db()
        with conn.cursor() as cursor:
            cursor.execute("""
                INSERT INTO users (email, name, surname, birth_date, phone, password) 
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (email, name, surname, birth_date, phone, password))
            conn.commit()
        conn.close()
        
        return "Регистрация успешна! <a href='/'>На главную</a>"
        
    except Exception as e:
        return f"Ошибка: {e}"
    



@app.route('/search')
def search():
    query = request.args.get('query', '').lower().strip()
    
    # Если запрос пустой - возвращаемся на главную
    if not query:
        return redirect(url_for('home'))
    
    search_pages = {
        'каталог': 'catalog',
        'админ': 'admin_panel',  # ВАЖНО: у вас функция называется admin_panel, а не admin
        'администратор': 'admin_panel',
        'admin': 'admin_panel',
        'профиль': 'profile',
        'личный кабинет': 'profile',
        'регистрация': 'register',
        'рега': 'register',
        'светлая тема': 'index_light',
        'темная тема': 'home',
        'вход': 'login',
        'войти': 'login',
        'главная': 'home',
        'на главную': 'home'
    }
    
    # Проверяем точное совпадение
    if query in search_pages:
        return redirect(url_for(search_pages[query]))
    
    # Проверяем частичное совпадение
    for key, page in search_pages.items():
        if key in query or query in key:
            return redirect(url_for(page))
    
    # Если ничего не найдено - показываем страницу с ошибкой
    return render_template('search_not_found.html', query=query)

if __name__ == '__main__':
    app.run(debug=True, port=5000)