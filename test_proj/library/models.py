from __future__ import annotations
from typing import Any, Optional, Type

from django.db import models
from django.db.models.fields.related_descriptors import ReverseManyToOneDescriptor
from django.contrib.auth import get_user_model

# ContentType — системная таблица, в которой Django хранит информацию о типах моделей (какое приложение, какое имя модели).
# Например: запись app_label='library', model='book' — это «тип Book».
from django.contrib.contenttypes.models import ContentType

# • GenericForeignKey — класс, который позволяет одной записи (Tag) указывать на объект любой модели через пару полей
#   (content_type + object_id).
from django.contrib.contenttypes.fields import GenericForeignKey, GenericRelation

# Получаем текущую модель пользователя проекта. Это функция из django.contrib.auth —
# она вернёт модель, указанную в AUTH_USER_MODEL в settings.py проекта,
# или стандартную django.contrib.auth.models.User, если не переопределяли.
User = get_user_model()


class Author(models.Model):
    """ Модель Author - профиль автора, связанный 1:1 с моделью User.

        Общее назначение:
            Представляет автора (domain entity) и содержит поля, специфичные для автора:
            связь с объектом пользователя (User), биографию и рейтинг.

        Наследование:
            - django.db.models.Model — базовый класс для ORM-моделей Django.

        Поля (каждое поле — экземпляр Field из django.db.models.fields):
            user: OneToOneField[User]
                - Связь "один-к-одному" c моделью User.
                - on_delete=models.CASCADE:
                    * поведение при удалении связанного User - каскадное удаление объекта Author.
                - related_name='author_profile':
                    * имя обратной связи: из экземпляра User можно получить Author через user.author_profile.
                Откуда берётся:
                    - OneToOneField — класс поля в Django (django.db.models).
                    - related_name, on_delete — параметры, определяемые разработчиком (строки/константы),
                      но их семантика — из Django.
            bio: TextField
                - Большой текст (биография). blank=True означает, что поле может быть пустым в формах.
            rating: IntegerField
                - Целое число (рейтинг). default=0 — значение по умолчанию.

        Методы:
            __str__(self) -> str:
                Возвращает читабельное представление объекта.
                В примере используется self.user.full_name — обращение к свойству модели User.
                Если такого атрибута нет - возможно AttributeError при вызове; обычно в проекте
                user.full_name либо реализуется через свойство модели User, либо заменяется на
                f'{self.user}' (email/username).
        """
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='author_profile')
    bio = models.TextField(blank=True)
    rating = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.user.full_name} (author)'


class Category(models.Model):
    '''Модель Category — категория/жанр книги.

    Назначение:
        Категории используются для классификации книг. Простейшая модель с уникальным именем.

    Поля:
        name: CharField
            - max_length=100 — максимальная длина.
            - unique=True — уникальность на уровне БД.

    Примечание:
        Это типичный справочник; можно расширить slug-полем или описанием.
    '''
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class BookCategory(models.Model):
    '''Явная промежуточная модель (through) для ManyToMany Book<->Category.

    Зачем нужна:
        Иногда требуется хранить дополнительные данные о связи many-to-many:
            - added_at — когда привязали категорию к книге,
            - note — комментарий/контекст привязки и т.п.

    Поля:
        book: ForeignKey['Book']
            - Ссылка на модель Book (в примере используется строковая нотация 'library.Book').
              Строка полезна, если Book определена ниже или в другом приложении.
            - on_delete=models.CASCADE — удаление книги удаляет запись связи.

        category: ForeignKey[Category]
            - Ссылка на Category; on_delete=models.CASCADE.

        added_at: DateTimeField(auto_now_add=True)
            - Автоматическое проставление даты/времени при создании записи.

        note: TextField(blank=True)
            - Дополнительное поле примечания.'''
    book = models.ForeignKey('Book', on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)
    note = models.TextField(blank=True)


class Book(models.Model):
    ''' Модель Book — запись о книге.

    Поля:
        title: CharField(max_length=200)
            - Название книги.

        author: ForeignKey[Author]
            - Внешний ключ на Author (много книг — одному автору).
            - related_name='books' — обратный дескриптор: author.books возвращает менеджер связанных книг.
            - on_delete=models.CASCADE — каскадное удаление.

        categories: ManyToManyField[Category]
            - Связь многие-ко-многим через промежуточную модель BookCategory:
              through=BookCategory.
            - related_name='books' — позволяет делать category.books.all().
            - blank=True — поле необязательно (для форм).

        published_date: DateField()
            - Дата публикации.

    Важные техники Django, использованные здесь:
        - through=BookCategory — явная промежуточная таблица: Django не создаёт автоматическую
          таблицу many-to-many, а использует указанную модель BookCategory (таблицу описанную выше) где
          можно хранить дополнительные поля (note, added_at и т.д.)..
        - related_name — имя для обратной связи.
    '''
    title = models.CharField(max_length=200)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    categories = models.ManyToManyField(Category, related_name='books', blank=True, through=BookCategory)
    # Если бы Django создавал автоматическую таблицу было бы так:
    # categories = models.ManyToManyField(Category, related_name='books', blank=True)
    published_date = models.DateField()

    def __str__(self):
        return f'{self.title} - {self.author}'


# ---------------------------
# Пользовательский менеджер
# ---------------------------
class HorrorBookManager(models.Manager):
    '''Кастомный менеджер для фильтрации книг категории 'horror'.
    Наследование:
        - django.db.models.Manager — базовый класс менеджера в Django.
    Назначение:
        Предоставить удобный интерфейс Book.horrors для получения только книг в категории "horror".
    Возвращаемое значение:
        QuerySet[Book] — все книги, связанные с категорией 'horror'.
    '''

    def get_queryset(self):
        '''Cтандартный метод менеджера, который должен возвращать QuerySet книг (набор строк из таблицы book),
         отфильтрованных по категории 'horror'.
        Django использует его как источник данных для всех операций менеджера (filter, all, etc).

        Steps:
            1. Получает или создаёт объект Category с именем 'horror'.
               → Category.objects.get_or_create(name='horror') — гарантирует, что категория 'horror' существует.
               (get_or_create — метод менеджера модели Category (Django),
               возвращает кортеж (instance, created))
            2. Берёт базовый queryset через super().get_queryset()
               (т.е. QuerySet для модели Book).
               super().get_queryset() возвращает базовый QuerySet,
то есть все книги без фильтров — эквивалент Book.objects.all()

.filter(categories=horror_category) — это уже дополнительный фильтр,
который ограничивает набор книг только теми, у которых есть категория "horror".
            3. Фильтрует его .filter(categories=horror_category).

        Возвращает:
            django.db.models.query.QuerySet — отфильтрованный набор объектов Book.

        Notes:
            - Параметр categories=horror_category использует отношение ManyToManyField (through BookCategory).
            - Альтернативная форма filter(categories__in=[horror_category]) тоже работала бы.'''
        horror_category, _ = Category.objects.get_or_create(name='horror')
        # return super().get_queryset().filter(categories__in=horror_category)
        return super().get_queryset().filter(categories=horror_category)


# Привязываем менеджер к модели Book динамически:
# Book.add_to_class('horrors', HorrorBookManager())
#
# Что делает add_to_class:
#   - add_to_class — утилита метакласса модели (ModelBase), позволяющая добавить
#     атрибут (поле, менеджер, метод) в класс модели уже после его объявления.
#   - Обычно эквивалентно объявлению: horrors = HorrorBookManager() в теле класса Book.
#   - Используется для динамической подстановки менеджеров/полей.
#
# После вызова:
#   Book.horrors — менеджер HorrorBookManager.
Book.add_to_class('horrors', HorrorBookManager())


class Tag(models.Model):
    '''Общее назначение: унифицированно «прикреплять» метки/тэги к любым моделям в проекте
    (к книгам, авторам, задачам и т.д.), не делая для каждой модели отдельной таблицы тегов.

    Attributes:
        name: строковое поле с max длиной 50, где хранится сам текст тега, например "horror", "classic".
        content_type:
            - ContentType - хранит записи вида: «модель Book», «модель Author», «модель Task» и т.п.
                            (для каждой модели в проекте есть одна строка ContentType).
                            Через неё мы «говорим», к какому типу объекта мы привязаны.
            - ForeignKey(ContentType, ...) — значит в Tag хранится ссылка на строку таблицы django_content_type.
            - on_delete=models.CASCADE — если запись в django_content_type будет удалена (редко происходит),
                                         связанные теги удалятся автоматически.
        object_id: поле, где хранится id конкретного объекта того типа, который указан в content_type.
                   Например, если content_type = «Book», а object_id = 2, это означает «этот тег прикреплён к книге с id=2».
                   - PositiveIntegerField — означает, что мы ожидаем положительные целые id (обычно PK — автоинкремент).
                   Важно: тип этого поля должен соответствовать типу первичного ключа модели, к которой будут привязываться теги.
                   Если у тебя PK — BigInteger или UUID, нужно выбрать другое поле (например, PositiveBigIntegerField или UUIDField).
        content_object:
            - GenericForeignKey - объединяет content_type + object_id в удобную «виртуальную» ссылку на реальный объект.
                                  На Python-уровне ты сможешь писать tag.content_object и получать экземпляр модели
                                  (например, объект Book). При присвоении tag.content_object = some_book Django автоматически
                                  установит content_type и object_id под нужные значения.
            - 'content_type', 'object_id' — это строки: имена полей в этой же модели. Их нужно указать точно так же;
                                            менять их местами или давать другие имена можно, но тогда строки в
                                            GenericForeignKey должны соответствовать.
        created_at: поле для времени создания тега.
            - auto_now_add=True — Django сам установит дату/время при создании записи (и больше не изменит).
    '''
    name = models.CharField(max_length=50)
    content_type = models.ForeignKey(ContentType, on_delete=models.CASCADE)
    object_id = models.PositiveIntegerField()
    content_object = GenericForeignKey('content_type', 'object_id')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        '''Внутренний класс Django-модели для настроек таблицы.

        Attributes:
            unique_together: правило уникальности: комбинация (имя тега, тип объекта, id объекта) должна быть уникальной.
                             То есть нельзя дважды повесить тег "horror" на одну и ту же книгу. Это контролируется как
                             ограничение базы данных (Django создаст соответствующий индекс/ограничение).
            indexes:
                    Создаётся индекс по колонкам (content_type, object_id) чтобы запросы вида
                    WHERE content_type = X AND object_id = Y выполнялись быстрее. Такие запросы — именно то,
                    что используется, когда мы ищем теги для конкретного объекта.
                    Ты выбираешь, какие поля индексировать; Django поддерживает индексирование.
        '''
        unique_together = ('name', 'content_type', 'object_id')
        indexes = [models.Index(fields=['content_type', 'object_id'])]

    def __str__(self):
        '''Строковое представление объекта Tag (для вывода в админке/репл/print).

        content_object будет показывать строковый вид реального объекта, например "1984 - Orwell (author)".
        '''
        return f'{self.name} - {self.content_object}'


class DynamicLink(models.Model):
    '''Общее назначение: хранить произвольные связи/ссылки между любыми двумя объектами в системе.
       Это как «универсальная таблица связей»: откуда (source) → куда (target) с типом связи relation_type.

       Attributes:
            source_ct: cсылка на тип исходного объекта (ContentType).
                - related_name — это имя обратной связи с ContentType: если взять some_content_type.outgoing_links.all()
                  получишь ссылки, где этот content_type выступает как источник.
                - on_delete=models.CASCADE — при удалении записи в django_content_type удаляются связанные ссылки.
            source_id: id конкретного исходного объекта.
            source: виртуальная ссылка, которая при обращении возвращает реальный объект-источник (например, Book(id=2)).

            target_ct, target_id, target: аналогичны source_ct, source_id, source, но для цели (куда указывает связь).
                - related_name у target_ct — позволяет узнать, какие ссылки ведут на объекты данного типа.

            relation_type: текстовое поле, обозначающее тип связи, например: "references", "is_translation_of", "recommends", "related".
                           Это твоя семантика: ты решаешь, какие строки будут означать.
            created_at: время создания связи.
    '''
    source_ct = models.ForeignKey(ContentType, on_delete=models.CASCADE, related_name='outgoing_links')
    source_id = models.PositiveIntegerField()
    source = GenericForeignKey('source_ct', 'source_id')

    target_ct = models.ForeignKey(ContentType, on_delete=models.CASCADE, related_name='incoming_links')
    target_id = models.PositiveIntegerField()
    target = GenericForeignKey('target_ct', 'target_id')

    relation_type = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.source} - {self.relation_type} - {self.target}'
