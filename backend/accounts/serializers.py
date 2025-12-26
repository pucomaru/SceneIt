from movies.models import Genre
from .models import UserGenre, User
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    genres = serializers.ListField(child=serializers.IntegerField(), write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'gender', 'birth_date', 'genres']

    def validate_username(self, value):
        if len(value) < 5:
            raise serializers.ValidationError("아이디는 최소 5자 이상이어야 합니다.")
        return value

    def validate_password(self, value):
        if len(value) < 8:
            raise serializers.ValidationError("비밀번호는 최소 8자 이상이어야 합니다.")
        return value

    def create(self, validated_data):
        genres_data = validated_data.pop('genres', [])
        validated_data['nickname'] = validated_data['username']  # ✅ 자동 설정
        user = User.objects.create_user(**validated_data)

        for genre_id in genres_data:
            UserGenre.objects.create(user=user, genre_id=genre_id)
        return user


class MyProfileSerializer(serializers.ModelSerializer):
    profile_image_url = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'profile_image_url', 'gender', 'birth_date','nickname']

    def get_profile_image_url(self, obj):
        request = self.context.get('request')
        if obj.profile_image:
            return request.build_absolute_uri(obj.profile_image.url)
        return None

class SimpleUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email']

class CustomUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email','nickname']
        
##username 변경경
class NicknameUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['nickname']