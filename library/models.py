from django.db import models
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator

class SoftDeleteQuerySet(models.QuerySet):

    def delete(self):
        return self.update(is_deleted=True)

class SoftDeleteManager(models.Manager):

    def get_queryset(self):
        return SoftDeleteQuerySet(self.model, using=self._db).filter(is_deleted=False)


class SoftDeleteModel(models.Model):
    is_deleted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    objects = SoftDeleteManager()
    all_objects = models.Manager()

    class Meta:
        abstract = True

    def delete(self, using=None, keep_parents=False):
        self.is_deleted = True
        self.save()


class Author(SoftDeleteModel):
    full_name = models.CharField(max_length=255)
    date_of_birth = models.DateField(null=True, blank=True)
    biography = models.TextField(null=True, blank=True)

    class Meta:
        ordering = ['full_name']

    def __str__(self):
        return self.full_name

class Book(SoftDeleteModel):
    title = models.CharField(max_length=255)
    author = models.ForeignKey(Author, on_delete=models.CASCADE, related_name='books')
    isbn = models.CharField(max_length=13, unique=True)
    published_year = models.PositiveIntegerField()
    total_copies = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    available_copies = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['title']

    def clean(self):
        if self.available_copies > self.total_copies:
            raise ValidationError(
                'Available copies qiymati total copies dan katta bo\'lishi mumkin emas.'
            )

    def __str__(self):
        return f'{self.title} ({self.isbn})'

class Borrow(SoftDeleteModel):

    class Status(models.TextChoices):
        BORROWED = 'borrowed', 'Borrowed'
        RETURNED = 'returned', 'Returned'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='borrows')
    book = models.ForeignKey(Book, on_delete=models.CASCADE, related_name='borrows')
    borrow_date = models.DateTimeField(auto_now_add=True)
    due_date = models.DateTimeField()
    return_date = models.DateTimeField(null=True, blank=True)
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.BORROWED,
    )

    class Meta:
        ordering = ['-borrow_date']

    def __str__(self):
        return f'{self.user.username} - {self.book.title} ({self.status})'
