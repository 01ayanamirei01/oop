from datetime import date
from django.test import Client, TestCase
from django.urls import reverse
from .forms import MediaForm
from .models import AudioBook, Book, Movie
from .services import MediaFactory

class MovieModelTests(TestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title='Интерстеллар',
            creator='Christopher Nolan',
            publication_date=date(2014, 11, 7),
            duration=169,
            format='IMAX',
            director='Christopher Nolan',
        )

    def test_movie_creation(self):
        self.assertEqual(self.movie.duration, 169)
        self.assertEqual(self.movie.format, 'IMAX')
        self.assertEqual(self.movie.director, 'Christopher Nolan')

    def test_movie_methods(self):
        self.assertEqual(self.movie.get_description(), "Фильм 'Интерстеллар' режиссера Christopher Nolan")
        self.assertEqual(self.movie.play_trailer(), "Воспроизведение трейлера фильма 'Интерстеллар'")

    def test_polymorphic_behavior(self):
        book = Book.objects.create(title='Clean Code', creator='Robert C. Martin', publication_date=date(2008, 8, 1), isbn='9780132350884', page_count=464)
        audiobook = AudioBook.objects.create(title='Dune', creator='Frank Herbert', publication_date=date(1965, 8, 1), duration=1260, narrator='Simon Vance')
        descriptions = [book.get_description(), self.movie.get_description(), audiobook.get_description()]
        self.assertIn("Книга 'Clean Code' автора Robert C. Martin, 464 стр.", descriptions)
        self.assertIn("Фильм 'Интерстеллар' режиссера Christopher Nolan", descriptions)
        self.assertIn("Аудиокнига 'Dune', читает Simon Vance", descriptions)

    def test_downloadable_mixin_usage(self):
        self.assertEqual(self.movie.download(), 'Скачивание Интерстеллар началось...')

class MovieIntegrationTests(TestCase):
    def test_factory_creates_movie(self):
        movie = MediaFactory.create_media('movie', title='Матрица', creator='The Wachowskis', publication_date=date(1999, 3, 31), duration=136, format='DVD', director='The Wachowskis')
        self.assertIsInstance(movie, Movie)
        self.assertEqual(movie.director, 'The Wachowskis')

    def test_media_form_creates_movie(self):
        form = MediaForm(data={'media_type': 'movie', 'title': 'Начало', 'creator': 'Christopher Nolan', 'publication_date': '2010-07-16', 'duration': 148, 'format': 'BluRay', 'director': 'Christopher Nolan'})
        self.assertTrue(form.is_valid(), form.errors)
        movie = form.save()
        self.assertEqual(Movie.objects.count(), 1)
        self.assertEqual(movie.director, 'Christopher Nolan')

    def test_media_form_validates_movie_fields(self):
        form = MediaForm(data={'media_type': 'movie', 'title': 'Тестовый фильм', 'creator': 'Создатель', 'publication_date': '2024-01-01'})
        self.assertFalse(form.is_valid())
        self.assertIn('duration', form.errors)
        self.assertIn('format', form.errors)
        self.assertIn('director', form.errors)

    def test_movie_action_dispatch(self):
        movie = Movie.objects.create(title='Аватар', creator='James Cameron', publication_date=date(2009, 12, 18), duration=162, format='3D', director='James Cameron')
        client = Client()
        response = client.post(reverse('media_library:media_action', kwargs={'media_type': 'movie', 'item_id': movie.id}), {'action': 'play_trailer'}, HTTP_X_REQUESTED_WITH='XMLHttpRequest')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['result'], "Воспроизведение трейлера фильма 'Аватар'")
