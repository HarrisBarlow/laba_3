import sqlite3  # sqlite3 будет работать с тем же файлом БД, что и в консольном этапе.
from flask import Flask, render_template, request, redirect, url_for  # Базовые функции Flask: шаблоны, формы, редирект, сборка URL.

app = Flask(__name__)  # Создаём Flask-приложение; __name__ помогает Flask найти templates и другие ресурсы.

DB_NAME = "todo.db"  # Файл БД (он уже создан скриптом db_setup.py).

def get_connection():  # Простая функция, чтобы не копировать connect() в каждой строке.
    return sqlite3.connect(DB_NAME)  # Возвращаем новое соединение с БД.

@app.route("/")  # Главная страница: покажем список задач.
def index():
    conn = get_connection()  # Открываем соединение с базой.
    cursor = conn.cursor()  # Создаём курсор для выполнения SQL.
    cursor.execute("SELECT id, title, is_done FROM tasks ORDER BY id DESC")  # Читаем задачи и сортируем так, чтобы новые были сверху.
    tasks = cursor.fetchall()  # Получаем список задач (список кортежей).
    conn.close()  # Закрываем соединение, чтобы не держать файл заблокированным.

    return render_template("index.html", tasks=tasks)  # Передаём tasks в шаблон Jinja2.

@app.route("/add", methods=["POST"])  # Этот роут принимает данные формы (POST) и добавляет задачу.
def add_task():
    title = request.form.get("title", "").strip()  # Берём поле title из формы; get безопаснее, чем form[«title»].
    if not title or not title.strip():  # Простая проверка: если пусто - ничего не добавляем.
        error = "Заполните поле"
        return render_template("index.html", error=error)  # Возвращаем пользователя на главную.

    conn = get_connection()  # Открываем соединение с БД.
    cursor = conn.cursor()  # Создаём курсор.
    cursor.execute("INSERT INTO tasks (title,is_done) VALUES (?,?)", (title,"Не сделанно"))  # Добавляем задачу; (title,) - кортеж из 1 элемента.
    conn.commit()  # Сохраняем изменения, иначе новая строка может не записаться в файл.
    conn.close() # Закрываем соединение.
    return redirect(url_for("index"))

@app.route("/delete/<int:id>", methods=["POST"])  # Этот роут принимает данные формы (POST) и добавляет задачу.
def delete_task(id):
    conn = get_connection()  # Открываем соединение с БД.
    cursor = conn.cursor()  # Создаём курсор.
    cursor.execute("delete from tasks where id = ?",(id,))  # Добавляем задачу; (title,) - кортеж из 1 элемента.
    conn.commit()  # Сохраняем изменения, иначе новая строка может не записаться в файл.
    conn.close()

    return redirect(url_for("index")) # После добавления возвращаемся на главную страницу.

@app.route("/update/<int:id>", methods=["POST"])  # Этот роут принимает данные формы (POST) и добавляет задачу.
def update_task(id):
    conn = get_connection()  # Открываем соединение с БД.
    cursor = conn.cursor()  # Создаём курсор.
    cursor.execute("UPDATE tasks SET is_done = ? WHERE id = ?", ("Сделанно",id))  # Добавляем задачу; (title,) - кортеж из 1 элемента.
    conn.commit()  # Сохраняем изменения, иначе новая строка может не записаться в файл.
    conn.close() # Закрываем соединение.
    return redirect(url_for("index"))

@app.route("/update2/<int:id>", methods=["POST"])  # Этот роут принимает данные формы (POST) и добавляет задачу.
def update_task2(id):
    conn = get_connection()  # Открываем соединение с БД.
    cursor = conn.cursor()  # Создаём курсор.
    cursor.execute("UPDATE tasks SET is_done = ? WHERE id = ?", ("Не сделанно",id))  # Добавляем задачу; (title,) - кортеж из 1 элемента.
    conn.commit()  # Сохраняем изменения, иначе новая строка может не записаться в файл.
    conn.close() # Закрываем соединение.
    return redirect(url_for("index"))

if __name__ == "__main__":  # Стандартная проверка: код ниже выполнится только при запуске файла напрямую.
    app.run(debug=True)  # Запускаем сервер разработки; debug=True удобен на практике (показывает ошибки).
