from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken
from .models import Author, Book, Borrow


class BorrowFlowTest(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(username='reader', password='pass12345')
        self.author = Author.objects.create(full_name='Test Author')
        self.book = Book.objects.create(
            title='Test Book', author=self.author, isbn='1234567890123',
            published_year=2020, total_copies=2, available_copies=2,
        )
        token = RefreshToken.for_user(self.user).access_token
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')

    def test_borrow_decreases_available(self):
        due = timezone.now() + timedelta(days=7)
        response = self.client.post('/api/borrows/borrow/', {
            'book': self.book.id, 'due_date': due.isoformat(),
        }, format='json')
        self.assertEqual(response.status_code, 201)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 1)

    def test_cannot_borrow_twice(self):
        due = timezone.now() + timedelta(days=7)
        self.client.post('/api/borrows/borrow/', {
            'book': self.book.id, 'due_date': due.isoformat(),
        }, format='json')
        response = self.client.post('/api/borrows/borrow/', {
            'book': self.book.id, 'due_date': due.isoformat(),
        }, format='json')
        self.assertEqual(response.status_code, 400)

    def test_return_increases_available(self):
        due = timezone.now() + timedelta(days=7)
        borrow_resp = self.client.post('/api/borrows/borrow/', {
            'book': self.book.id, 'due_date': due.isoformat(),
        }, format='json')
        borrow_id = borrow_resp.data['id']
        response = self.client.post(f'/api/borrows/{borrow_id}/return_book/', format='json')
        self.assertEqual(response.status_code, 200)
        self.book.refresh_from_db()
        self.assertEqual(self.book.available_copies, 2)
        self.assertEqual(response.data['status'], 'returned')
