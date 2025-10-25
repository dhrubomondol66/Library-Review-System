from rest_framework import viewsets, permissions, filters, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Avg
from django_filters.rest_framework import DjangoFilterBackend
from django.core.exceptions import PermissionDenied
from .models import Category, Book, Review
from .serializers import CategorySerializer, BookListSerializer, BookDetailSerializer, ReviewSerializer
from django.shortcuts import render

def base(request):
    return render(request, "base.html") 

class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.IsAdminUser]  # only admin manage categories; change as needed

    def get_permissions(self):
        if self.action in ('list','retrieve'):
            return [permissions.AllowAny()]
        return [permissions.IsAdminUser()]

class BookViewSet(viewsets.ModelViewSet):
    queryset = Book.objects.all().prefetch_related('reviews')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category__id','author']
    search_fields = ['title','author']
    ordering_fields = ['title','created_at']
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        if self.action in ('list',):
            return BookListSerializer
        return BookDetailSerializer

    def get_queryset(self):
        qs = Book.objects.all().annotate(avg_rating=Avg('reviews__rating'))
        return qs

    def perform_create(self, serializer):
        # Only admin can create books
        if not self.request.user.is_staff:
            raise PermissionDenied("Only admin can add books.")
        serializer.save()

    def perform_update(self, serializer):
        if not self.request.user.is_staff:
            raise PermissionDenied("Only admin can update books.")
        serializer.save()

    def perform_destroy(self, instance):
        if not self.request.user.is_staff:
            raise PermissionDenied("Only admin can delete books.")
        instance.delete()

    @action(detail=True, methods=['get'], url_path='reviews', permission_classes=[permissions.AllowAny])
    def list_reviews(self, request, pk=None):
        book = self.get_object()
        reviews = book.reviews.all()
        page = self.paginate_queryset(reviews)
        if page is not None:
            serializer = ReviewSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        serializer = ReviewSerializer(reviews, many=True)
        return Response(serializer.data)

class ReviewViewSet(viewsets.ModelViewSet):
    queryset = Review.objects.select_related('user','book').all()
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['created_at','rating']
    ordering = ['-created_at']

    def perform_create(self, serializer):
        # Prevent non-authenticated
        serializer.save(user=self.request.user)
