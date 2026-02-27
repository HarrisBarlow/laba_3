import json
import os

# Имя файла для хранения данных
DB_FILE = "movies_db.json"


class Movie:
    """Класс, описывающий запись фильма."""

    def __init__(self, movie_id, title, year, genre, status, rating):
        self.id = movie_id
        self.title = title
        self.year = year
        self.genre = genre
        self.status = status  # 'План', 'Смотрю', 'Посмотрел'
        self.rating = rating  # 1-10

    def to_dict(self):
        """Преобразует объект в словарь для сохранения в JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "year": self.year,
            "genre": self.genre,
            "status": self.status,
            "rating": self.rating
        }

    @staticmethod
    def from_dict(data):
        """Создает объект из словаря (при загрузке из JSON)."""
        return Movie(
            data["id"],
            data["title"],
            data["year"],
            data["genre"],
            data["status"],
            data["rating"]
        )

    def __str__(self):
        """Красивый вывод информации о фильме."""
        return f"[{self.id}] {self.title} ({self.year}) | {self.genre} | {self.status} | Рейтинг: {self.rating}"


class MovieDatabase:
    """Управление базой данных фильмов."""

    def __init__(self):
        self.movies = []
        self.load_data()

    def load_data(self):
        """Загрузка данных из файла при старте."""
        if not os.path.exists(DB_FILE):
            self.movies = []
            return

        try:
            with open(DB_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.movies = [Movie.from_dict(item) for item in data]
            print(f"✅ Загружено {len(self.movies)} фильмов из базы.")
        except (json.JSONDecodeError, KeyError) as e:
            print(f"⚠️ Ошибка чтения файла базы данных: {e}. Начинаем с пустой базы.")
            self.movies = []

    def save_data(self):
        """Сохранение данных в файл."""
        try:
            with open(DB_FILE, "w", encoding="utf-8") as f:
                data = [movie.to_dict() for movie in self.movies]
                json.dump(data, f, ensure_ascii=False, indent=4)
            print("💾 Данные сохранены.")
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")

    def get_next_id(self):
        """Генерация уникального ID."""
        if not self.movies:
            return 1
        return max(movie.id for movie in self.movies) + 1

    def add_movie(self, title, year, genre, status, rating):
        """Добавление нового фильма."""
        new_id = self.get_next_id()
        new_movie = Movie(new_id, title, year, genre, status, rating)
        self.movies.append(new_movie)
        self.save_data()
        print(f"✅ Фильм '{title}' добавлен под ID {new_id}.")

    def delete_movie(self, movie_id):
        """Удаление фильма по ID."""
        for movie in self.movies:
            if movie.id == movie_id:
                self.movies.remove(movie)
                self.save_data()
                print(f"🗑️ Фильм '{movie.title}' удален.")
                return True
        print("❌ Фильм с таким ID не найден.")
        return False

    def edit_movie(self, movie_id, **kwargs):
        """Редактирование полей фильма."""
        for movie in self.movies:
            if movie.id == movie_id:
                if 'title' in kwargs: movie.title = kwargs['title']
                if 'year' in kwargs: movie.year = kwargs['year']
                if 'genre' in kwargs: movie.genre = kwargs['genre']
                if 'status' in kwargs: movie.status = kwargs['status']
                if 'rating' in kwargs: movie.rating = kwargs['rating']
                self.save_data()
                print("✏️ Данные фильма обновлены.")
                return True
        print("❌ Фильм с таким ID не найден.")
        return False

    def search_movies(self, query):
        """Поиск по названию (регистронезависимый)."""
        results = [m for m in self.movies if query.lower() in m.title.lower()]
        return results

    def filter_movies(self, status):
        """Фильтр по статусу."""
        results = [m for m in self.movies if m.status.lower() == status.lower()]
        return results

    def show_all(self):
        """Вывод всех фильмов."""
        if not self.movies:
            print("📭 Список фильмов пуст.")
            return
        for movie in self.movies:
            print(movie)


# --- Функции валидации ввода ---

def get_valid_int(prompt, min_val=None, max_val=None):
    """Запрашивает целое число с проверкой диапазона."""
    while True:
        try:
            value = int(input(prompt))
            if min_val is not None and value < min_val:
                print(f"⚠️ Значение должно быть не меньше {min_val}.")
                continue
            if max_val is not None and value > max_val:
                print(f"⚠️ Значение должно быть не больше {max_val}.")
                continue
            return value
        except ValueError:
            print("❌ Ошибка: введите целое число.")


def get_valid_string(prompt, allow_empty=False):
    """Запрашивает строку, проверяет на пустоту."""
    while True:
        value = input(prompt).strip()
        if not value and not allow_empty:
            print("⚠️ Поле не может быть пустым.")
            continue
        return value


def get_valid_status():
    """Запрашивает статус из разрешенного списка."""
    valid_statuses = ["Планирую посмотреть", "Смотрю", "Посмотрел"]
    while True:
        status = input(f"Статус ({', '.join(valid_statuses)}): ").strip()
        if status in valid_statuses:
            return status
        print(f"⚠️ Неверный статус. Выберите из: {', '.join(valid_statuses)}")


# --- Меню приложения ---

def main():
    db = MovieDatabase()

    while True:
        print("\n" + "=" * 30)
        print("🎬 МЕНЕДЖЕР СПИСКА ФИЛЬМОВ")
        print("=" * 30)
        print("1. Показать все фильмы")
        print("2. Добавить фильм")
        print("3. Найти фильм (по названию)")
        print("4. Фильтр по статусу")
        print("5. Редактировать фильм")
        print("6. Удалить фильм")
        print("0. Выход")

        choice = input("Выберите действие: ").strip()

        if choice == "1":
            db.show_all()

        elif choice == "2":
            print("\n--- Добавление фильма ---")
            title = get_valid_string("Название фильма: ")
            year = get_valid_int("Год выпуска: ", min_val=1900, max_val=2025)
            genre = get_valid_string("Жанр: ")
            status = get_valid_status()
            rating = get_valid_int("Рейтинг (1-10): ", min_val=1, max_val=10)

            db.add_movie(title, year, genre, status, rating)

        elif choice == "3":
            query = get_valid_string("Введите название для поиска: ")
            results = db.search_movies(query)
            if results:
                print(f"\n🔍 Найдено {len(results)} фильмов:")
                for m in results:
                    print(m)
            else:
                print("❌ Ничего не найдено.")

        elif choice == "4":
            status = get_valid_status()
            results = db.filter_movies(status)
            if results:
                print(f"\n🔍 Фильмы со статусом '{status}':")
                for m in results:
                    print(m)
            else:
                print("❌ Фильмов с таким статусом нет.")

        elif choice == "5":
            movie_id = get_valid_int("Введите ID фильма для редактирования: ")
            # Проверка существования
            exists = any(m.id == movie_id for m in db.movies)
            if not exists:
                print("❌ Фильм с таким ID не найден.")
                continue

            print("Оставьте поле пустым, чтобы не менять значение.")
            title = input(f"Новое название (Enter чтобы пропустить): ").strip()
            year_input = input(f"Новый год (Enter чтобы пропустить): ").strip()
            genre = input(f"Новый жанр (Enter чтобы пропустить): ").strip()
            status = input(f"Новый статус (Enter чтобы пропустить): ").strip()
            rating_input = input(f"Новый рейтинг (Enter чтобы пропустить): ").strip()

            updates = {}
            if title: updates['title'] = title
            if year_input:
                try:
                    updates['year'] = int(year_input)
                except ValueError:
                    print("⚠️ Год введен неверно, поле не обновлено.")
            if genre: updates['genre'] = genre
            if status:
                if status in ["Планирую посмотреть", "Смотрю", "Посмотрел"]:
                    updates['status'] = status
                else:
                    print("⚠️ Статус введен неверно, поле не обновлено.")
            if rating_input:
                try:
                    r = int(rating_input)
                    if 1 <= r <= 10:
                        updates['rating'] = r
                    else:
                        print("⚠️ Рейтинг должен быть 1-10.")
                except ValueError:
                    print("⚠️ Рейтинг введен неверно.")

            if updates:
                db.edit_movie(movie_id, **updates)
            else:
                print("⚠️ Никакие поля не были обновлены.")

        elif choice == "6":
            movie_id = get_valid_int("Введите ID фильма для удаления: ")
            db.delete_movie(movie_id)

        elif choice == "0":
            print("👋 До свидания!")
            break

        else:
            print("❌ Неверная команда. Выберите число от 0 до 6.")


if __name__ == "__main__":
    main()