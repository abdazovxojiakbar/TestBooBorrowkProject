from django.contrib import admin
from .models import Author, Book, Borrow


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    list_display = ['id', 'full_name', 'date_of_birth']
    search_fields = ['full_name']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ['id', 'title', 'author', 'isbn', 'available_copies', 'total_copies']
    list_filter = ['published_year']
    search_fields = ['title', 'isbn']


@admin.register(Borrow)
class BorrowAdmin(admin.ModelAdmin):
    list_display = ['id', 'user', 'book', 'status', 'borrow_date', 'due_date', 'return_date']
    list_filter = ['status']
