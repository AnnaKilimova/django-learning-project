from django.contrib.contenttypes.models import ContentType
from .models import Author, Book, Tag

# • GenericRelation — это вспомогательное поле, которое добавляют в класс целевой модели (Book, Author и т.д.),
#   чтобы получить обратную связь от Tag в виде менеджера (book.tags.all()), как будто Tag был обычным ForeignKey.
#   GenericRelation не создаёт новых колонок в БД — это декларация на уровне Python/Django,
#   чтобы у модели появился удобный доступ к связанным Generic-объектам.
from django.contrib.contenttypes.fields import GenericForeignKey,GenericRelation

def attach_generic(model_class, related_model, name=None, object_id_field='object_id', content_type_field='content_type'):
    '''
    Attributes:
        model_class: класс модели, к которому ты хочешь добавить обратную связь (например Book или Author). Это класс, не экземпляр.
        related_model: класс модели, которая хранит generic-ссылки, т.е. Tag в данном случае.
        name: имя атрибута (поле/менеджер), которое будет добавлено в model_class. Если не передать, функция придумает имя сама.
            - related_model.__name__: имя класса Tag.
        object_id_field: имя поля в related_model, где хранится id целевого объекта. В Tag мы это прописали как object_id.
        content_type_field: имя FK поля в related_model, которое хранит ContentType (в Tag у нас оно content_type).

        related_model (Tag): класс, который содержит content_object = GenericForeignKey(...).
                             GenericRelation «смотрит» на этот класс, чтобы знать, куда хранится связь.
        object_id_field: имя поля в Tag, которое хранит object_id.
        content_type_field: имя поля в Tag, которое хранит FK на ContentType.
        related_query_name: имя, по которому потом можно фильтровать Tag.objects.filter(<related_query_name>=obj) или наоборот.

        add_to_class: метод метакласса моделей Django; добавляет атрибут в сам класс в рантайме.
                      После вызова ты сможешь делать:
                      Book.tags_set.all()       # если name == 'tags_set' и ты обращаешься к классу
                      some_book.tags_set.all()  # обращение через экземпляр

                      Важно: это изменение меняется в памяти Python при импорте; если ты будешь добавлять relation после того,
                      как Django уже подгрузил модель где-то ещё — поведение может отличаться. Лучше делать это на этапе
                      инициализации приложения (AppConfig.ready()).

                      return model_class, relation: Возвращает кортеж с классом и созданным relation — не обязательно,
                      но может быть удобно для тестирования.



    '''
    if name is None:
        name = related_model.__name__.lower() + 's_set'

    # GenericRelation добавляет в model_class атрибут (в нашем случае relation), который ведёт себя как менеджер:
    # book.tags_set.all() (в зависимости от выбранного name).
    # Это — обратная сторона GenericForeignKey: ты получаешь удобный доступ из объекта (Book → его теги).
    relation = GenericRelation(
        related_model,
        object_id_field=object_id_field,
        content_type_field=content_type_field,
        related_query_name=model_class.__name__.lower()
    )

    model_class.add_to_class(name, relation)
    print(f'Added relation: {model_class.__name__}.{name}')
    return model_class, relation

# Пробегаем по моделям Book и Author и добавляем им обратную ссылку на Tag.
# После этого ты получаешь примерно такие атрибуты:
# Book.tags_set и Author.tags_set (имена зависят от дефолта)
# Или если ты передашь name='tags', то Book.tags — удобнее.
for model in [Book, Author]:
    attach_generic(model,Tag)

def get_tags(instance):
    ctype = ContentType.objects.get_for_model(instance)
    return Tag.objects.filter(content_type=ctype, object_id=instance.id)