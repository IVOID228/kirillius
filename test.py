import pymysql

try:
    conn = pymysql.connect(
        host='localhost',
        user='root',
        password='145605125_Tebaw',
        charset='utf8mb4'
    )
    print("✅ MySQL работает!")
    
    # Создадим БД
    cursor = conn.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS my_site")
    print("✅ База данных my_site создана")
    
    conn.close()
except Exception as e:
    print(f"❌ Ошибка: {e}")