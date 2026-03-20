from media.models import AudioBook, Book, Movie

class MediaFactory:
    creators = {
        'book': Book,
        'movie': Movie,
        'audiobook': AudioBook,
    }

    @classmethod
    def get_media_class(cls, media_type):
        return cls.creators.get(media_type)

    @classmethod
    def get_all_media_types(cls):
        return tuple(cls.creators.keys())

    @classmethod
    def create_media(cls, media_type, **kwargs):
        media_class = cls.get_media_class(media_type)
        if not media_class:
            raise ValueError(f'Неизвестный тип медиа: {media_type}')
        return media_class.objects.create(**kwargs)
