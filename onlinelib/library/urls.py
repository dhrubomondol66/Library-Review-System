from rest_framework.routers import DefaultRouter
from django.urls import path, include
from .views import BookViewSet, ReviewViewSet, CategoryViewSet, base
from rest_framework.authtoken.views import obtain_auth_token

router = DefaultRouter()
router.register(r'books', BookViewSet, basename='book')
router.register(r'reviews', ReviewViewSet, basename='review')
router.register(r'categories', CategoryViewSet, basename='category')

urlpatterns = [
    path('', base, name='dashboard'),  # Root URL shows frontend base page
    path('api/', include(router.urls)),      # API endpoints under /api/
    path('api/auth/token/', obtain_auth_token, name='api_token_auth'),
]
