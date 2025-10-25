from django.contrib import admin
from .models import Category, Book, Review

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    search_fields = ['name']

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title','author','category','created_at')
    search_fields = ('title','author')
    list_filter = ('category',)
    readonly_fields = ()

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ('book','user','rating','created_at')
    search_fields = ('book__title','user__username','comment')
    list_filter = ('rating',)
