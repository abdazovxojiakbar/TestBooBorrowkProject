from rest_framework.routers import DefaultRouter  # ViewSet uchun URL'larni avtomatik yasaydi
from .views import AuthorViewSet, BookViewSet, BorrowViewSet

router = DefaultRouter()
# 'authors' -> /api/authors/ , /api/authors/<id>/ avtomatik yaratiladi.
router.register(r'authors', AuthorViewSet, basename='author')
router.register(r'books', BookViewSet, basename='book')
# 'borrows' -> /api/borrows/ va qo'shimcha amallar:
#   /api/borrows/borrow/        (kitob olish)
#   /api/borrows/<id>/return_book/  (qaytarish)
#   /api/borrows/history/       (tarix)
router.register(r'borrows', BorrowViewSet, basename='borrow')
urlpatterns = router.urls
