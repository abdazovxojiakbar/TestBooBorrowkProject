from rest_framework import serializers  # DRF serializer asboblari
from .models import Author, Book, Borrow  # serializatsiya qilinadigan modellar


class AuthorSerializer(serializers.ModelSerializer):

    class Meta:
        model = Author
        fields = ['id', 'full_name', 'date_of_birth', 'biography', 'created_at']
        read_only_fields = ['id', 'created_at']


class BookSerializer(serializers.ModelSerializer):

    author_name = serializers.CharField(source='author.full_name', read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'title', 'author', 'author_name', 'isbn',
            'published_year', 'total_copies', 'available_copies', 'created_at',
        ]
        read_only_fields = ['id', 'created_at']

    def validate_total_copies(self, value):

        if value < 1:
            raise serializers.ValidationError("Total copies musbat son bo'lishi kerak.")
        return value

    def validate_available_copies(self, value):
        if value < 0:
            raise serializers.ValidationError("Available copies manfiy bo'lishi mumkin emas.")
        return value

    def validate(self, attrs):
        total = attrs.get('total_copies')
        if total is None and self.instance:
            total = self.instance.total_copies
        available = attrs.get('available_copies')
        if available is None and self.instance:
            available = self.instance.available_copies
        if total is not None and available is not None and available > total:
            raise serializers.ValidationError(

            )
        return attrs

    def create(self, validated_data):
        if 'available_copies' not in validated_data:
            validated_data['available_copies'] = validated_data['total_copies']
        return super().create(validated_data)


class BorrowSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source='user.username', read_only=True)
    book_title = serializers.CharField(source='book.title', read_only=True)

    class Meta:
        model = Borrow
        fields = [
            'id', 'user', 'book', 'book_title', 'borrow_date',
            'due_date', 'return_date', 'status',
        ]
        read_only_fields = [
            'id', 'user', 'borrow_date', 'return_date', 'status',
        ]


class BorrowCreateSerializer(serializers.Serializer):
    book = serializers.PrimaryKeyRelatedField(queryset=Book.objects.all())
    due_date = serializers.DateTimeField()
