# 🚀 Общая цель
Работа с приложением library, в котором есть 4 модели:
- Author — автор книги
- Book — книга
- Category — жанр
- BookCategory — таблица-связка между книгой и жанром
<p>чтобы проверить в shell, как эти модели связаны между собой
и как через ORM Django получать данные.<br>

*🧩Author — это “специальный тип пользователя”.*<br>
*Например есть такие виды пользователей и права пользователей:* <br>
- *Читатель = Читать книги, ставить лайки, писать отзывы*
- *Автор = Писать книги, редактировать свои тексты*
- *Администратор = Модерировать контент*

<br>*Тогда логика такая:*
- *есть общая таблица User (у всех — email, пароль, т.д.)*
- *есть таблица Author, которая расширяет пользователя: добавляет поля вроде bio, rating, pseudonym и т. д.*
***То есть каждый автор — это пользователь, но не каждый пользователь — это автор.***

### 🔹 1. Создание миграций

```bash
% python manage.py makemigrations library
```
**Что происходит:** Django сравнивает все models.py с предыдущими миграциями и создаёт library/migrations/0001_initial.py — файл с SQL-инструкциями для создания таблиц.<br>
**Почему важно:** миграции — это схема БД. Без них migrate ничего не создаст.<br>
**Что реально создаётся в БД:** Пока ничего! Этот файл — инструкция. Чтобы применить её - следующая команда 👇 
### 🔹 2. Применение миграций
```bash
% python manage.py migrate library
```
**Что происходит:** применяются миграции - создаются таблицы library_author, library_book, library_bookcategory, library_category (и системные — auth_user, django_migrations, django_admin_log и т.д.).
### 🔹 3. Подключение к postgres database в отдельном окне терминала и просмотра существующих таблиц
```bash
% psql -d postgres
```
```bash
\c task_db
```
```bash
\dt
```
```bash
 Schema |                Name                | Type  |    Owner    
--------+------------------------------------+-------+-------------
 public | accounts_billingaddress            | table | kilimovaann
 public | accounts_taskuser                  | table | kilimovaann
 public | accounts_taskuser_groups           | table | kilimovaann
 public | accounts_taskuser_user_permissions | table | kilimovaann
 public | auth_group                         | table | kilimovaann
 public | auth_group_permissions             | table | kilimovaann
 public | auth_permission                    | table | kilimovaann
 public | categories_category                | table | kilimovaann
 public | django_admin_log                   | table | kilimovaann
 public | django_content_type                | table | kilimovaann
 public | django_migrations                  | table | kilimovaann
 public | django_session                     | table | kilimovaann
 public | library_author                     | table | kilimovaann
 public | library_book                       | table | kilimovaann
 public | library_bookcategory               | table | kilimovaann
 public | library_category                   | table | kilimovaann
 public | tasks_billingaddress               | table | kilimovaann
 public | tasks_task                         | table | kilimovaann
(18 rows)
```
### 🔹 4. Открытие интерактивной оболочки
```bash
% python manage.py shell_plus
```
**Что происходит:** Это расширенный shell (из пакета django-extensions), который автоматически импортирует все модели проекта,
и позволяет сразу писать команды Python, не импортируя вручную.
### 🔹 5. Получаем модель пользователя
```bash
>>> User = get_user_model()
```
**Что происходит:** Django возвращает текущую модель пользователя, которая указана в ***settings.AUTH_USER_MODEL*** (и находится в приложении accounts), а не стандартную *auth.User*.
### 🔹 6. С о з д а н и е  П О Л Ь З О В А Т Е Л Я
```bash
>>> user = User.objects.create(email='orwell@gmail.com', phone_number='1234567899', last_name='Orwell')
>>> user
<TaskUser: orwell@gmail.com>
```
**Что происходит:** Создаёт запись в таблице accounts_taskuser. Django автоматически добавит id (первичный ключ).<br>
**Как проверить в БД:**
```bash
SELECT * FROM accounts_taskuser;
```
```bash
 id |                                         password                                          |          last_login           | is_superuser |      email       | phone_number | first_name | last_name | date_of_birth | profile_picture | is_staff | is_active |          date_joined          | prefered_language 
----+-------------------------------------------------------------------------------------------+-------------------------------+--------------+------------------+--------------+------------+-----------+---------------+-----------------+----------+-----------+-------------------------------+-------------------
  1 | pbkdf2_sha256$1000000$1Km1MRIkEtvKzmLxdOWk0B$FDX3WRsqhUoPMRzGUXuduVMQSoleNFHxkTFcriKK78k= | 2025-10-24 21:34:24.474824+01 | t            | hk@hk.com        | 1234567890   |            |           |               |                 | t        | t         | 2025-10-24 21:26:38.666309+01 | en-GB
  4 |                                                                                           |                               | f            | orwell@gmail.com | 1234567899   |            | Orwell    |               |                 | f        | t         | 2025-10-29 15:13:23.802844+00 | en-GB
(2 rows)

```
### 🔹 7. С о з д а н и е  А В Т О Р А
```bash
>>> author = Author.objects.create(user=user, bio='British writer', rating=98)
>>> author
<Author: Orwell (author)>
```
**Как проверить в БД:**
```bash
SELECT * FROM library_author;
```
```bash
 id |      bio       | rating | user_id 
----+----------------+--------+---------
  1 | British writer |     98 |       4
(1 row)
```
- **🙍‍ Создадим второго автора без bio**
```bash
>>> from django.contrib.auth import get_user_model
>>> User = get_user_model()
>>> user2 = User.objects.create(email='king@gmail.com', last_name='King')
>>> author2 = Author.objects.create(user=user2, rating=80)
```
**Как проверить в БД:**
```bash
SELECT * FROM library_author;
```
```bash
 id |      bio       | rating | user_id 
----+----------------+--------+---------
  1 | British writer |     98 |       4
  2 |                |     80 |       5
(2 rows)
```
### 🔹 8. Создание К А Т Е Г О Р И Й
```bash
>>> fiction = Category.objects.create(name='Science fiction')
>>> fiction
<Category: Science fiction>
```
```bash
>>> dystopia = Category.objects.create(name='Dystopia fiction')
>>> dystopia 
<Category: Dystopia fiction>
```
**Как проверить в БД:**
```bash
SELECT * FROM library_category;
```
```bash
 id |       name       
----+------------------
  1 | Science fiction
  2 | Dystopia fiction
(2 rows)
```
### 🔹 9. Создание К Н И Г
```bash
>>> from datetime import date
>>> book = Book.objects.create(title='1984', author=author, published_date = date(1960, 3, 4))
>>> book
<Book: 1984 - Orwell (author)>
>>> book2 = Book.objects.create(title='The Shining', author=Author.objects.get(user__email='king@gmail.com'), published_date=date(1977, 1, 28))
```
**Как проверить в БД:**
```bash
SELECT * FROM library_book;
```
```bash
 id |    title    | published_date | author_id 
----+-------------+----------------+-----------
  1 | 1984        | 1960-03-04     |         1
  2 | The Shining | 1977-01-28     |         2
(2 rows)
```
### 🔹 10. Добавление категорий к книге (через ManyToMany)
```bash
>>> book.categories.add(fiction, dystopia)
>>> book.categories.all()
<QuerySet [<Category: Science fiction>, <Category: Dystopia fiction>]>
```
**Как проверить в БД:**
```bash
SELECT * FROM library_bookcategory;
```
```bash
 id |           added_at            | note | book_id | category_id 
----+-------------------------------+------+---------+-------------
  1 | 2025-10-29 19:36:15.09678+00  |      |       1 |           1
  2 | 2025-10-29 19:36:15.097932+00 |      |       1 |           2
(2 rows)
```
### 🔹 11. Создание связи вручную через BookCategory
```bash
>>> BookCategory.objects.create(book=book, category=fiction, note='Added manually')
<BookCategory: BookCategory object (3)>
```
**Зачем:** иногда нужно добавить поле note или другое, чего нет в обычной m2m-связи.<br>
**Как проверить в БД:**
```bash
SELECT * FROM library_bookcategory;
```
```bash
 id |           added_at            |      note      | book_id | category_id 
----+-------------------------------+----------------+---------+-------------
  1 | 2025-10-29 19:36:15.09678+00  |                |       1 |           1
  2 | 2025-10-29 19:36:15.097932+00 |                |       1 |           2
  3 | 2025-10-29 20:09:27.581102+00 | Added manually |       1 |           1
(3 rows)
```
### 🔹 12. Менеджер HorrorBookManager
```bash
>>> from library.models import Book, HorrorBookManager
>>> Book.add_to_class('horrors', HorrorBookManager())
>>> Book.horrors.all()
<QuerySet []>
```
**Что делает:**
- Добавляет новый менеджер horrors к модели Book.
- HorrorBookManager.get_queryset() фильтрует книги, у которых категория 'horror'.
- То есть, Book.horrors.all() = Book.objects.filter(categories__name='horror').
**Как проверить, что работает:**
1. Создать категорию horror:
```bash
>>> horror, _ = Category.objects.get_or_create(name='horror')
```
**Как проверить в БД:**
```bash
SELECT * FROM library_category;
```
```bash
id |       name       
----+------------------
  1 | Science fiction
  2 | Dystopia fiction
  3 | horror
(3 rows)
```
2. Добавить её к книге:
```bash
>>> book.categories.add(horror)
```
**Как проверить в БД:**
```bash
SELECT * FROM library_bookcategory;
```
```bash
 id |           added_at            |      note      | book_id | category_id 
----+-------------------------------+----------------+---------+-------------
  1 | 2025-10-29 19:36:15.09678+00  |                |       1 |           1
  2 | 2025-10-29 19:36:15.097932+00 |                |       1 |           2
  3 | 2025-10-29 20:09:27.581102+00 | Added manually |       1 |           1
  4 | 2025-10-29 21:24:54.522508+00 |                |       1 |           3
(4 rows)
```
**Проверить:**
```bash
>>> Book.horrors.all()
<QuerySet [<Book: 1984 - Orwell (author)>]>
```
### 🔹 13. Проверка связей в обратном направлении
```bash
>>> author.books.all()
<QuerySet [<Book: 1984 - Orwell (author)>]>
```
**Что происходит:** Возвращаются все книги, где Book.author = this author.
<br>*Если у Book.author стоит related_name='books', Django создаёт обратный менеджер author.books.*
### 🔹 14. Создаем и применяем миграции после добавления моделей Tag и DynamicLink
```bash
% python manage.py makemigrations library
% python manage.py migrate library
```
**Как проверить в БД:**
```bash
SELECT * FROM library_dynamiclink;
```
```bash
 id | source_id | target_id | relation_type | created_at | source_ct_id | target_ct_id 
----+-----------+-----------+---------------+------------+--------------+--------------
(0 rows)
```
```bash
task_db=# SELECT * FROM library_tag;
```
```bash
 id | name | object_id | created_at | content_type_id 
----+------+-----------+------------+-----------------
(0 rows)
```
### 🔹 15. Запрос всех категории из таблицы library_category
```bash
% python manage.py shell_plus
>>> Category.objects.all()
<QuerySet [<Category: Science fiction>, <Category: Dystopia fiction>, <Category: horror>]>
```
**Смысл:** убедиться, что справочник “категорий” доступен — чтобы можно было с ними дальше работать (например, добавлять книги к категориям).
### 🔹 16. Создаем вторую книгу первому автору
```bash
>>> author = Author.objects.first()
>>> book1 = Book.objects.first()
>>> from datetime import date
>>> book2 = Book.objects.create(title='Title of', author=author, published_date=date(1990, 6, 6))
>>> book1
<Book: 1984 - Orwell (author)>
>>> book2
<Book: Title of - Orwell (author)>
```
## *-- model Tag --*
### 🔹17. Создаём тег, привязанный к конкретному объекту (Book)
```bash
>>> Tag.objects.create(content_object=book1, name='fantasy')
<Tag: fantasy - 1984 - Orwell (author)>
```
```bash
# == DATABASE ==
SELECT * FROM library_tag;
```
```bash
id |  name   | object_id |          created_at           | content_type_id 
----+---------+-----------+-------------------------------+-----------------
  1 | fantasy |         1 | 2025-10-30 23:11:43.029402+00 |              13
(1 row)
```
***Вывод:***
- *Тег fantasy связан с книгой, у которой id=1.*
- *Поле content_type_id указывает на тип модели (library.book),*
- *а object_id — на конкретную запись (экземпляр книги).*
### 🔹18. Создаём тег для другой модели (Author)
***Цель:*** *Убедиться, что тег может быть связан с другим типом объекта, например, с автором.*
```bash
>>> Tag.objects.create(content_object=author, name='Awesome author')
<Tag: Awesome author - Orwell (author)>
```
```bash
# == DATABASE ==
SELECT * FROM library_tag;
```
```bash
 id |      name      | object_id |          created_at           | content_type_id 
----+----------------+-----------+-------------------------------+-----------------
  1 | fantasy        |         1 | 2025-10-30 23:11:43.029402+00 |              13
  2 | Awesome author |         1 | 2025-10-30 23:17:46.562416+00 |              14
(2 rows)
```
**Вывод:** Теперь content_type_id=14 — это тип модели library.author,
а object_id=1 — id конкретного автора.
<br> 📘 Т.о., одна таблица Tag может ссылаться на объекты разных моделей.
### 🔹19. Создаём ещё один тег и разбираемся, откуда берётся object_id
***Цель:** Понять, что object_id — это просто id объекта (первичный ключ), а не какая-то особая логика Django.*
```bash
# == DATABASE ==
SELECT * FROM library_book;
```
```bash
id |    title    | published_date | author_id 
----+-------------+----------------+-----------
  1 | 1984        | 1960-03-04     |         1
  3 | The Shining | 1977-01-28     |         2
  4 | Title of    | 1990-06-06     |         1
```
*Видим что тут нет id=2: мы удалили ранее книгу под этим id*
<br>***Первичный ключ (id) создаётся автоматически через sequence (последовательность) и не меняется!!!***

```bash
# == DATABASE ==
SELECT * FROM library_tag;
```
```bash
 id |      name      | object_id |          created_at           | content_type_id 
----+----------------+-----------+-------------------------------+-----------------
  1 | fantasy        |         1 | 2025-10-30 23:11:43.029402+00 |              13
  2 | Awesome author |         1 | 2025-10-30 23:17:46.562416+00 |              14
  3 | drama          |         4 | 2025-10-30 23:24:07.58865+00  |              13
(3 rows)
```
***Вывод:** object_id — это id самого объекта, на который указывает тег.
Django использует это значение, чтобы “найти” объект через content_object.*
### 🔹20. Проверяем, что теги действительно записались в базу
```bash
>>> Tag.objects.all()
<QuerySet [<Tag: fantasy - 1984 - Orwell (author)>, <Tag: Awesome author - Orwell (author)>, <Tag: drama - Title of - Orwell (author)>]>
```
***Вывод:** Все созданные теги корректно отображаются и связаны с объектами.*
### 🔹21. Проверяем, как тег “находит” свой объект
***Цель:** Убедиться, что content_object действительно возвращает экземпляр связанной модели.*
```bash
>>> f_ct = Tag.objects.first()
>>> f_ct
<Tag: fantasy - 1984 - Orwell (author)>
>>> f_ct.content_object
<Book: 1984 - Orwell (author)>
>>> f_ct.object_id
1
>>> f_ct.content_type
<ContentType: Library | book>

>>> l_ct = Tag.objects.last(); 
>>> l_ct
<Tag: drama - Title of - Orwell (author)>
>>>l_ct.content_object
<Book: Title of - Orwell (author)>
>>> l_ct.object_id
4
>>> l_ct.content_type
<ContentType: Library | book>
```
***Вывод:*** *Каждый тег хранит:*
- *object_id — id объекта;*
- *content_type — тип модели;*
- *content_object — сам объект, к которому тег “прикреплён”.*
### 🔹22. Обновление объекта из базы
***Цель:** Обновить данные объекта из БД, если они были изменены вручную.*
```bash
>>> book1.refresh_from_db()
```
*Метод refresh_from_db() перезагружает данные из БД. Полезно, если объект был изменён в админке или в SQL напрямую.*
### 🔹 23. Фильтрация тегов по подстроке
***Цель:** Научиться искать теги по имени и получить связанные объекты.*
```bash
>>> Tag.objects.filter(name__icontains='fantasy')[0].content_object
<Book: 1984 - Orwell (author)>
>>> book1
<Book: 1984 - Orwell (author)>
```
***Вывод:** Можно фильтровать теги по подстроке (icontains) и сразу получать связанный объект через content_object.*
### 🔹24. Изменение связей через админку и консоль
```bash
>>> book1 = Book.objects.first()
>>> book1
<Book: 1984 - Orwell (author)>
>>> book1.id
1

>>> Tag.objects.filter(name__icontains='fantasy')[0].content_object
<Book: 1984 - Orwell (author)>

>>> book2 = Book.objects.last()
>>> book2.id
4
```
*Меняем в админке: LIBRARY → Tags → fantasy - Test via psql → Object id:*
<br>id c 1 (текущий) на 4.
```bash
>>> Tag.objects.filter(name__icontains='fantasy')[0].content_object
<Book: Title of - Orwell (author)>
```
*Теперь тег указывает на другую книгу.*

<br>***Меняем в админке:** LIBRARY → Tags → fantasy - Test via psql → Content type:*
<br>Content type на Tasks | Task и возвращаем Object id = 1
```bash
>>> Tag.objects.filter(name__icontains='fantasy')[0].content_object
<Task: Test via psql | created at: 2025-10-24 20:36:23.423069+00:00 | updated_at: 2025-10-24 20:36:23.423095+00:00>
>>> Tag.objects.filter(name__icontains='fantasy')[0].object_id
1
>>> Tag.objects.filter(name__icontains='fantasy')[0].content_type
<ContentType: Tasks | task>
```
***⚠️ Примечание:** В реальных проектах content_type и object_id не редактируют вручную —
это демонстрация принципа работы GenericForeignKey.*

<br>***Работа с ContentType вручную (через консоль):***
```bash
>>> ContentType.objects.filter(model='category')
<QuerySet [<ContentType: Categories | category>, <ContentType: Library | category>]>

>>> ContentType.objects.filter(model='category', app_label='categories')
<QuerySet [<ContentType: Categories | category>]>

>>> tg_ct = ContentType.objects.get(app_label='categories', model='category')
>>> tg_ct
<ContentType: Categories | category>

>>> test_tag = Tag.objects.filter(name__icontains='fantasy').first()
>>> test_tag
<Tag: fantasy - Test via psql | created at: 2025-10-24 20:36:23.423069+00:00 | updated_at: 2025-10-24 20:36:23.423095+00:00>
>>> test_tag.content_type = tg_ct
>>> test_tag.content_type
<ContentType: Categories | category>
>>> test_tag.save()
```
*После сохранения - в админке Content type автоматически меняется на Categories | category.* <br>
<br> **✅ Итог:**
- Таблица Tag — универсальный способ связывать любые модели между собой.
- Django хранит тип модели в content_type, id объекта — в object_id,
и объединяет их в одно логическое поле content_object.
- GenericForeignKey делает работу с такими связями максимально простой и прозрачной.
## *-- model DynamicLink & attach_generic--*
### 🔹25. Динамическое подключение обобщённых (generic) связей между моделями.
***Цель:** чтобы одна модель (Tag) могла быть связана с разными другими моделями (Book, Author и любыми другими) — без ForeignKey.*
#### 🥇 Шаг 1. Импортируем всё нужное
```bash
>>> from library.models import Author, Book, Tag
>>> from library.utils import attach_generic, get_tags
Added relation: Book.tags_set
Added relation: Author.tags_set
```
#### 🥈 Шаг 2. Добавляем связи (если не добавлены при импорте utils)
```bash
>>> attach_generic(Book, Tag, name='book_tags')
Added relation: Book.book_tags
(<class 'library.models.Book'>, <django.contrib.contenttypes.fields.GenericRelation: book_tags>)
>>> attach_generic(Author, Tag, name='author_tags')
Added relation: Author.author_tags
(<class 'library.models.Author'>, <django.contrib.contenttypes.fields.GenericRelation: author_tags>)
```
#### 🥉 Шаг 3. Проверяем результат
```bash
>>> book1 = Book.objects.first()
>>> author1 = Author.objects.first()
```
#### 🧾 Шаг 4. Проверяем теги
```bash
>>> book1.book_tags.all()
<QuerySet []>
>>> author1.author_tags.all()
<QuerySet [<Tag: Awesome author - Orwell (author)>]>
# или
>>> get_tags(book1)
<QuerySet []>
>>> get_tags(author1)
<QuerySet [<Tag: Awesome author - Orwell (author)>]>
```
**✅ Итог**
- attach_generic() корректно создаёт динамические связи;
- Book и Author умеют получать свои теги напрямую;




```bash

```

```bash

```