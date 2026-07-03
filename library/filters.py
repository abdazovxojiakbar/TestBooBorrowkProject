import django_filters
from .models import Book, Borrow


class BookFilter(django_filters.FilterSet):

    author = django_filters.NumberFilter(field_name='author__id')
    year = django_filters.NumberFilter(field_name='published_year')
    available = django_filters.BooleanFilter(method='filter_available')

    class Meta:
        model = Book
        fields = ['author', 'year', 'available']

    def filter_available(self, queryset, name, value):

        if value:
            return queryset.filter(available_copies__gt=0)
        return queryset


class BorrowFilter(django_filters.FilterSet):
    status = django_filters.CharFilter(field_name='status')

    class Meta:
        model = Borrow
        fields = ['status']
