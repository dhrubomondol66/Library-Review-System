from rest_framework import serializers
from .models import Category, Book, Review
from django.contrib.auth import get_user_model

User = get_user_model()

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','name']

class BookListSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    average_rating = serializers.SerializerMethodField()
    reviews_count = serializers.SerializerMethodField()

    class Meta:
        model = Book
        fields = ['id','title','author','category','cover','description','average_rating','reviews_count']

    def get_average_rating(self, obj):
        return round(obj.average_rating() or 0, 2)

    def get_reviews_count(self, obj):
        return obj.reviews_count()

class BookDetailSerializer(BookListSerializer):
    # reuse plus maybe full description or extra fields
    class Meta(BookListSerializer.Meta):
        fields = BookListSerializer.Meta.fields + ['created_at']

class ReviewSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)

    class Meta:
        model = Review
        fields = ['id','book','user','rating','comment','created_at']
        read_only_fields = ['user','created_at']

    def validate_rating(self, value):
        if not 1 <= value <= 5:
            raise serializers.ValidationError("Rating must be between 1 and 5.")
        return value

    def create(self, validated_data):
        request = self.context['request']
        validated_data['user'] = request.user
        return super().create(validated_data)
