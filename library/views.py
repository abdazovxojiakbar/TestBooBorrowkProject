from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound
from .filters import BookFilter
from .filters import BorrowFilter

from .models import Author, Book, Borrow
from .serializers import (
    AuthorSerializer, BookSerializer, BorrowSerializer, BorrowCreateSerializer,
)
from .permissions import IsAdminOrReadOnly
from . import services


class AuthorViewSet(viewsets.ModelViewSet):
    queryset = Author.objects.all()
    serializer_class = AuthorSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ['full_name']
    ordering_fields = ['full_name', 'created_at']


class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all()
    serializer_class = BookSerializer
    permission_classes = [IsAdminOrReadOnly]


    filterset_class = BookFilter
    search_fields = ['title', 'isbn']
    ordering_fields = ['title', 'published_year']


class BorrowViewSet(viewsets.ModelViewSet):
    serializer_class = BorrowSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ['get', 'post', 'head', 'options']
    filterset_class = BorrowFilter
    ordering_fields = ['borrow_date', 'due_date']

    def get_queryset(self):
        return Borrow.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def borrow(self, request):
        serializer = BorrowCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        borrow = services.borrow_book(
            user=request.user,
            book=serializer.validated_data['book'],
            due_date=serializer.validated_data['due_date'],
        )

        return Response(BorrowSerializer(borrow).data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['post'])
    def return_book(self, request, pk=None):
        try:
            borrow = self.get_queryset().get(pk=pk)
        except Borrow.DoesNotExist:
            raise NotFound('Bunday ijara topilmadi.')
        borrow = services.return_book(borrow)

        return Response(BorrowSerializer(borrow).data, status=status.HTTP_200_OK)

    @action(detail=False, methods=['get'])
    def history(self, request):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = BorrowSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = BorrowSerializer(queryset, many=True)
        return Response(serializer.data)
