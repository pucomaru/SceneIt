from rest_framework import serializers
from .models import Movie, Genre, Rating, FeaturedPoster

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['tmdb_id', 'name']

class MovieSerializer(serializers.ModelSerializer):
    genres = GenreSerializer(many=True)

    class Meta:
        model = Movie
        fields = [
            'id', 'tmdb_id', 'title', 'poster_url', 'release_date','backdrop_url',
            'overview', 'runtime', 'vote_average', 'available_ott', 'genres'
        ]
class SimpleMovieSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'tmdb_id', 'title', 'poster_url']

class MovieListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Movie
        fields = ['id', 'title', 'poster_url', 'vote_average']

class RatingSerializer(serializers.ModelSerializer):
    user_id = serializers.IntegerField(source='user.id', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    user_email = serializers.EmailField(source='user.email', read_only=True)  
    profile_image_url = serializers.SerializerMethodField()
    movie_title = serializers.CharField(source='movie.title', read_only=True)  # ✅ 이 줄 추가
    movie_id = serializers.IntegerField(source='movie.tmdb_id', read_only=True)  # ✅ 여기 tmdb_id 써야 함
    nickname = serializers.CharField(source='user.nickname', read_only=True)

    class Meta:
        model = Rating
        fields = ['id', 'user_id', 'movie_id', 'username', 'user_email', 'score', 'content', 'nickname', 'created_at', 'profile_image_url', 'movie_title']
        read_only_fields = ['user_id', 'created_at', 'user_email', 'username']

    def get_profile_image_url(self, obj):
        request = self.context.get('request', None)

        if obj.user.profile_image:
            if request:
                return request.build_absolute_uri(obj.user.profile_image.url)
            else:
                return obj.user.profile_image.url  # fallback
        return None

class FeaturedPosterSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeaturedPoster
        fields = ['id', 'poster_url']

class MyPageReviewSerializer(serializers.ModelSerializer):
    movie_title = serializers.CharField(source='movie.title', read_only=True)

    class Meta:
        model = Rating
        fields = ['id', 'content', 'movie_title']