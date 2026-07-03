
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import ValidationError

from .models import Book, Borrow


def borrow_book(user, book, due_date):
    with transaction.atomic():
        book = Book.objects.select_for_update().get(pk=book.pk)

        if book.available_copies <= 0:
            raise ValidationError("Bu kitobning mavjud nusxasi yo'q.")

        already_borrowed = Borrow.objects.filter(
            user=user,
            book=book,
            status=Borrow.Status.BORROWED,
        ).exists()
        if already_borrowed:
            raise ValidationError(
                'Siz bu kitobni hali qaytarmagansiz, qayta ijaraga ololmaysiz.'
            )

        borrow = Borrow.objects.create(
            user=user,
            book=book,
            due_date=due_date,
            status=Borrow.Status.BORROWED,
        )
        book.available_copies -= 1
        book.save()

    return borrow


def return_book(borrow):
    with transaction.atomic():
        borrow = Borrow.objects.select_for_update().get(pk=borrow.pk)

        if borrow.status == Borrow.Status.RETURNED:
            raise ValidationError('Bu kitob allaqachon qaytarilgan.')

        # Qaytarish jarayoni:
        borrow.return_date = timezone.now()
        borrow.status = Borrow.Status.RETURNED
        borrow.save()
        book = borrow.book
        book.available_copies += 1
        book.save()

    return borrow
