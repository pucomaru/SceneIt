from django.urls import path
from . import views
from .views import youtube_trailer

app_name='movies'

urlpatterns = [

    path('', views.movie_list, name='movie-list'), 
     
    # path('save-genres/', views.save_genres, name='save-genres'),
    path('genres/', views.genre_list, name='genre-list'),
    path('search/', views.search_movies, name='search_movies'),

    # 좋아요 기능 
    path('<int:tmdb_id>/like/', views.toggle_movie_like, name='movie-like-toggle'),
    path('<int:tmdb_id>/is-liked/', views.is_movie_liked, name='movie-like-check'),  
    path('liked/', views.liked_movies, name='liked-movies'),

    # 영화 상세정보 
    path('<int:tmdb_id>/', views.movie_detail, name='movie-detail'),

    # 영화 평점 
    path('<int:movie_id>/ratings/', views.rating_list_create, name='rating-list-create'),
    path('ratings/<int:rating_id>/', views.rating_detail, name='rating-detail'),
    path('reviews/', views.my_reviews),

    # 영화 API 따오기 
    path('fetch-and-save/', views.fetch_and_save_popular_movies, name='fetch-save-movie'),

    # 영화 데이터 확인
    path('fetch/populardata/',views.tmdb_popular_sample, name='check'),

    # 영화 20개 
    path('limited/', views.limited_movies, name='limited-movies'),

    # 영화 추천
    path('recommend/genre/', views.recommend_movies),
    # # 영화 리뷰 가져오기 
    # path('my-reviews/', views.my_reviews, name='my-reviews'),
    path('recommend/weather/', views.weather_recommendation),
    # 오픈 AI 이용
    path('ai/trailer-narration/', views.generate_trailer_narration),

    # TTS API 
    path('ai/trailer-voice/', views.generate_voice, name='generate-voice'),

    # 오픈 API 포스터
    path('ai/poster-image/', views.generate_poster_image, name='generate-poster'),

    path('youtube-trailer/', youtube_trailer, name='youtube-trailer'),

    path('ai-review/', views.ai_review),

    path('preferred/', views.preferred_movies, name='preferred-movies'),

]