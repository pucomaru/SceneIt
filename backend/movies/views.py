import requests
import re
import openai
import os
import random
from openai import OpenAI

from django.http import JsonResponse
from django.conf import settings
from django.shortcuts import get_object_or_404
from django.db.models import Q
from elevenlabs.client import ElevenLabs
from elevenlabs import Voice, VoiceSettings

from rest_framework.permissions import AllowAny

from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from rest_framework.exceptions import PermissionDenied

from .models import Genre, MovieLike, Movie, Rating, Keyword, FeaturedPoster
from .serializers import MovieSerializer, RatingSerializer, FeaturedPosterSerializer, MyPageReviewSerializer

TMDB_BACKDROP_BASE_URL = "https://image.tmdb.org/t/p/w1280"
TMDB_IMAGE_BASE_URL = "https://image.tmdb.org/t/p/w500"

# 키워드 전처리
def is_valid_keyword(name):
    name = name.strip()
    # 길이 제한 (2 ~ 15자)
    if len(name) < 2 or len(name) > 15:
        return False
    # 공백, 숫자, 특수문자, 하이픈 포함 → 제외
    if re.search(r'[ \d\W_]', name):
        return False
    # 영어 외 문자 포함 시 제외
    if re.search(r'[^a-zA-Z]', name):
        return False

    return True

# 인기 영화 저장 (TMDB API)
@api_view(['POST'])
def fetch_and_save_popular_movies(request):
    created_count = 0

    for page in range(166, 170):  # 59page까지 뽑음
        url = "https://api.themoviedb.org/3/movie/popular"
        params = {
            "api_key": settings.TMDB_API_KEY,
            "language": "ko-KR",
            "page": page
        }
        res = requests.get(url, params=params)
        if res.status_code != 200:
            continue
        data = res.json().get('results', [])

        for item in data:
            title = item.get("title", "")
            if not re.search(r"[가-힣]", title):
                continue  # 한글 없는 영화 제외

            tmdb_id = item["id"]
            if Movie.objects.filter(tmdb_id=tmdb_id).exists():
                continue

            # 상세정보 요청
            detail_url = f"https://api.themoviedb.org/3/movie/{tmdb_id}"
            detail_res = requests.get(detail_url, params={"api_key": settings.TMDB_API_KEY, "language": "ko-KR"})
            if detail_res.status_code != 200:
                continue
            detail_data = detail_res.json()

            if detail_data.get("adult") == True:
                continue

            # 키워드 요청
            keyword_url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/keywords"
            kw_res = requests.get(keyword_url, params={"api_key": settings.TMDB_API_KEY})
            keywords_data = kw_res.json().get("keywords", [])

            # OTT 요청
            provider_url = f"https://api.themoviedb.org/3/movie/{tmdb_id}/watch/providers"
            provider_res = requests.get(provider_url, params={"api_key": settings.TMDB_API_KEY})
            ott_string = ""
            try:
                kr_data = provider_res.json().get("results", {}).get("KR", {})
                ott_list = kr_data.get("flatrate", [])
                ott_names = [p["provider_name"] for p in ott_list if p.get("provider_name")]
                ott_string = ", ".join(sorted(set(ott_names)))
            except:
                pass

            # Movie 저장
            movie = Movie.objects.create(
                tmdb_id=tmdb_id,
                title=title,
                poster_url=TMDB_IMAGE_BASE_URL + item["poster_path"] if item.get("poster_path") else None,
                backdrop_url=TMDB_BACKDROP_BASE_URL + item["backdrop_path"] if item.get("backdrop_path") else None,
                release_date=detail_data.get("release_date"),
                overview=detail_data.get("overview"),
                runtime=detail_data.get("runtime"),
                vote_average=detail_data.get("vote_average"),
                available_ott=ott_string
            )

            # 장르 연결
            for g in detail_data.get("genres", []):
                try:
                    genre = Genre.objects.get(pk=g["id"])
                    movie.genres.add(genre)
                except Genre.DoesNotExist:
                    continue

            # 키워드 연결
            for kw in keywords_data:
                if is_valid_keyword(kw["name"]):
                    keyword_obj, _ = Keyword.objects.get_or_create(
                        tmdb_id=kw["id"],
                        defaults={"name": kw["name"]}
                    )
                    movie.keywords.add(keyword_obj)

            created_count += 1

    return Response(
        {"message": f"{created_count}개의 영화가 저장되었습니다."},
        status=status.HTTP_201_CREATED
    )

# TMDB 영화 데이터 확인 
@api_view(['GET'])
def tmdb_popular_sample(request):
    url = 'https://api.themoviedb.org/3/movie/popular'
    params = {
        'api_key': settings.TMDB_API_KEY,
        'language': 'ko-KR',
        'page': 15, 
    }

    response = requests.get(url, params=params)
    data = response.json()

    return Response(data)

# 장르 리스트 API
@api_view(['GET'])
@permission_classes([AllowAny])
def genre_list(request):
    genres = Genre.objects.all().values('tmdb_id', 'name')
    return Response(list(genres))

# # 장르 ID -> 장르 이름 가져오기 
# def get_genre_names(genre_ids):
#     return list(Genre.objects.filter(id__in=genre_ids).values_list('name', flat=True))

# # TMDB에서 장르 데이터 따와서 DB에 저장
# def save_genres(request):
#     url = 'https://api.themoviedb.org/3/genre/movie/list'
#     params = {
#         'api_key': settings.TMDB_API_KEY,
#         'language': 'ko_KR'
#     }
#     response = requests.get(url, params=params)
#     data = response.json()

#     for genre in data.get('genres',[]):
#         Genre.objects.update_or_create(
#             id=genre['id'],
#             defaults={'name':genre['name']}
#         )

#     return JsonResponse({'status': 'ok', 'count': len(data.get('genres', []))})

# 영화 인기 영화 페이지 + 검색
@api_view(['GET'])
def movie_list(request):
    movies = Movie.objects.all()[:40]  # 정렬 없이 앞에서부터 30개
    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)

# 상세 영화 조회 
@api_view(['GET'])
def movie_detail(request, tmdb_id):
    try:
        movie = Movie.objects.get(tmdb_id=tmdb_id)
    except Movie.DoesNotExist:
        return Response({'error': '영화를 찾을 수 없습니다.'}, status=status.HTTP_404_NOT_FOUND)

    serializer = MovieSerializer(movie)
    return Response(serializer.data)

# 영화 검색 기능
@api_view(['GET'])
def search_movies(request):
    query = request.GET.get('query', '').strip()  # 기본값도 '' 처리!

    if not query:
        return Response([])  # 빈 리스트 반환
    
    movies = Movie.objects.filter(
        Q(title__icontains=query) | Q(overview__icontains=query)
    ).distinct()

    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)

# 좋아요한 영화 리스트 조회 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def liked_movies(request):
    user = request.user
    liked = MovieLike.objects.filter(user=user).select_related('movie')
    movies = [like.movie for like in liked]
    serializer = MovieSerializer(movies, many=True)
    return Response({
        "movies": serializer.data # 좋아요한 영화가 없어도 []로 반환
    })

# 영화 좋아요 여부 조회
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def is_movie_liked(request, tmdb_id):
    user = request.user
    movie = get_object_or_404(Movie, tmdb_id=tmdb_id)

    liked = MovieLike.objects.filter(user=user, movie=movie).exists()
    return Response({'liked': liked})

# 영화 좋아요 토글 기능 
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def toggle_movie_like(request, tmdb_id):
    user = request.user

    movie = get_object_or_404(Movie, tmdb_id=tmdb_id)

    like, created = MovieLike.objects.get_or_create(user=user, movie=movie)

    if not created:
        like.delete()
        return Response({'liked': False}, status=200)

    return Response({'liked': True}, status=201)

# 영화 평점 조회 및 생성 기능

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticatedOrReadOnly])
def rating_list_create(request, movie_id):
    movie = get_object_or_404(Movie, id=movie_id)

    if request.method == 'GET':
        ratings = Rating.objects.filter(movie=movie).select_related('user')
        serializer = RatingSerializer(ratings, many=True, context={'request': request})
        return Response(serializer.data)

    elif request.method == 'POST':
        if Rating.objects.filter(user=request.user, movie=movie).exists():
            return Response({'error': '이미 리뷰를 작성하셨습니다.'}, status=400)

        serializer = RatingSerializer(data=request.data, context={'request': request})  # ✅ 수정 포인트
        if serializer.is_valid():
            serializer.save(user=request.user, movie=movie)
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)


# 영화 평점 삭제 및 수정 
@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticatedOrReadOnly])
def rating_detail(request, rating_id):
    rating = get_object_or_404(Rating, id=rating_id)

    if request.user != rating.user:
        raise PermissionDenied("본인의 리뷰만 수정/삭제할 수 있습니다.")

    if request.method == 'PUT':
        serializer = RatingSerializer(rating, data=request.data, context={'request': request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        rating.delete()
        return Response(status=204)
    
# 영화 20개 테스트 
@api_view(['GET'])
@permission_classes([AllowAny]) 
def limited_movies(request):
    movies = FeaturedPoster.objects.all()
    serializer = FeaturedPosterSerializer(movies, many=True)
    return Response(serializer.data)

# 영화 추천 함수
@api_view(['POST'])
@permission_classes([AllowAny])
def recommend_movies(request):
    selected_ids = request.data.get('selected_ids', [])
    if not selected_ids or len(selected_ids) != 3:
        return Response({'error': '3개의 영화 ID를 제공해주세요.'}, status=400)

    # 선택한 영화 3편
    selected_movies = Movie.objects.filter(tmdb_id__in=selected_ids).prefetch_related('genres', 'keywords')

    # 점수 테이블: 장르는 2점, 키워드는 1점
    genre_scores = {}
    keyword_scores = {}

    for movie in selected_movies:
        for genre in movie.genres.all():
            genre_scores[genre.pk] = genre_scores.get(genre.pk, 0) + 2
        for keyword in movie.keywords.all():
            keyword_scores[keyword.pk] = keyword_scores.get(keyword.pk, 0) + 1

    # 추천 후보군 (선택한 영화 제외)
    candidates = Movie.objects.exclude(tmdb_id__in=selected_ids).prefetch_related('genres', 'keywords')

    scored_movies = []
    for movie in candidates:
        score = 0
        movie_genres = movie.genres.all()
        movie_keywords = movie.keywords.all()

        for genre in movie_genres:
            score += genre_scores.get(genre.pk, 0)
        for keyword in movie_keywords:
            score += keyword_scores.get(keyword.pk, 0)

        if score > 0:
            scored_movies.append((movie, score))

    # 점수 높은 순으로 정렬 후 20개만 반환
    scored_movies.sort(key=lambda x: x[1], reverse=True)
    top_movies = [movie for movie, _ in scored_movies[:20]]

    serializer = MovieSerializer(top_movies, many=True)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_reviews(request):
    reviews = Rating.objects.filter(user=request.user).select_related('movie').order_by('-created_at')
    serializer = RatingSerializer(reviews, many=True)
    return Response({'reviews': serializer.data})


@api_view(['GET'])
def weather_recommendation(request):
    genre_ids = request.GET.getlist('genres')  # 예: ?genres=18&genres=35
    movies = Movie.objects.filter(genres__tmdb_id__in=genre_ids).distinct()
    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)

# 오픈 API 이용 줄거리 만들기 
@api_view(['POST'])
@permission_classes([AllowAny])
def generate_trailer_narration(request):
    import openai
    from openai import OpenAI

    user_input = request.data.get('text', '').strip()

    if not user_input:
        return Response({'error': '입력값이 없습니다.'}, status=400)

    prompt = f"""
    당신은 헐리우드와 전 세계 영화계를 뒤흔드는 전설적인 시나리오 작가입니다.
    봉준호의 감수성과, 놀란의 구조, 드니 빌뇌브의 세계관을 동시에 갖춘 천재 감독 겸 작가입니다.

    지금 당신은 영화 제작자에게서 아래 키워드만 받은 상태입니다:

     키워드: {user_input}

    이 키워드들을 바탕으로, 다음 조건을 만족하는 영화 줄거리(로그라인)를 단단하게 작성하세요:

    - 현실과 맞닿아 있는 설정. 말도 안 되는 초딩 SF는 ❌
    - 단 한 문장만으로도 몰입시키는 시놉시스의 강렬함 필요
    - 2~3문장 이내. 실제 영화 포스터나 예고편에서 쓰일 수 있는 수준
    - 주인공의 갈등, 세계관, 전개를 응축해 담을 것
    - 약간의 상징성, 은유도 허용되지만, '진짜 영화처럼' 설득력 있게

    ※ 참고: '인터스텔라', '매드맥스', '드래곤 길들이기'. '아바타', '국제시장' 같은 실제 작품의 로그라인을 참고한 퀄리티 필요

    이제 최고의 영화 줄거리를 써주세요.
    """

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        response = client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": "당신은 영화 감독 겸 시나리오 작가입니다."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=300,
            temperature=0.95
        )

        narration = response.choices[0].message.content.strip()
        return Response({"narration": narration})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# tts 
@api_view(['POST'])
@permission_classes([AllowAny])
def generate_voice(request):
    text = request.data.get('text', '')
    if not text:
        return Response({'error': '텍스트를 입력해주세요.'}, status=400)

    try:
        client = ElevenLabs(api_key=settings.ELEVEN_API_KEY)

        # ⛳ convert는 generator를 반환함
        audio_stream = client.text_to_speech.convert(
            text=text,
            voice_id="jB1Cifc2UQbq1gR3wnb0",
            model_id="eleven_multilingual_v2",
            voice_settings={
                "stability": 0.5,
                "similarity_boost": 0.8
            }
        )

        filename = "narration_output.mp3"
        filepath = f"media/{filename}"

        # ✅ generator로부터 반복하며 바이트 쓰기
        with open(filepath, "wb") as f:
            for chunk in audio_stream:
                f.write(chunk)

        return Response({
            'audio_url': request.build_absolute_uri(f"/media/{filename}")
        })

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({"error": str(e)}, status=500)
    
# open api 포스터생성
@api_view(['POST'])
@permission_classes([AllowAny])
def generate_poster_image(request):

    prompt_text = request.data.get('text', '').strip()

    if not prompt_text:
        return Response({'error': '프롬프트 내용이 없습니다.'}, status=400)

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        response = client.images.generate(
            model="dall-e-2",  # 'dali-e-3' 또는 "dall-e-2"
            prompt=f"A cinematic movie poster. about: {prompt_text}. Style: realistic, dramatic lighting, centered composition, muted colors",
            size="1024x1024",
            # quality="standard", #dali-e-2 지원 
            n=1
        )

        image_url = response.data[0].url
        return Response({"image_url": image_url})

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({"error": str(e)}, status=500)


@api_view(['GET'])
def youtube_trailer(request):
    query = request.GET.get('query')
    if not query:
        return Response({'error': '쿼리 파라미터 누락'}, status=400)

    try:

        API_KEY = settings.YOUTUBE_API_KEY  # ✅ 콤마 제거
        url = 'https://www.googleapis.com/youtube/v3/search'
        params = {
            'part': 'snippet',
            'q': f'{query} 예고편',
            'type': 'video',
            'key': API_KEY,
            'maxResults': 1
        }

        res = requests.get(url, params=params)
        res.raise_for_status()
        data = res.json()

        if not data.get('items'):
            return Response({'error': '예고편을 찾을 수 없습니다'}, status=404)

        video_id = data['items'][0]['id']['videoId']
        return Response({'videoId': video_id})

    except requests.exceptions.HTTPError as http_err:
        print('❌ HTTP 오류:', http_err)
        return Response({'error': str(http_err)}, status=res.status_code)

    except Exception as e:
        print('❌ 예외 발생:', e)
        return Response({'error': str(e)}, status=500)



# ai가 쓴 리뷰
@api_view(['POST'])
@permission_classes([AllowAny])
def ai_review(request):
    from openai import OpenAI
    overview = request.data.get('overview')
    genres = request.data.get('genres', [])

    if not overview or not genres:
        return Response({'error': '줄거리와 장르가 필요합니다.'}, status=400)

    prompt = f"""
    다음은 영화의 줄거리와 장르입니다.

    [줄거리]
    {overview}

    [장르]
    {', '.join(genres)}

    위 내용을 바탕으로 자연스러운 영화 리뷰를 한 문단으로 작성해줘. 그리고 이 영화를 추천할 만한 사람 유형도 포함해줘. 예: '잔잔한 감동이 있는 영화로, 따뜻한 이야기를 좋아하는 분께 추천해요.'
    """

    try:
        client = OpenAI(api_key=settings.OPENAI_API_KEY)

        response = client.chat.completions.create(
            model="gpt-4o",  # 또는 gpt-3.5-turbo
            messages=[{"role": "user", "content": prompt}],
            temperature=0.8
        )

        result = response.choices[0].message.content.strip()
        return Response({'ai_review': result})
    
    except openai.RateLimitError:
        return Response({'error': '❗ OpenAI 사용량이 초과되었습니다.'}, status=429)

    except Exception as e:
        import traceback
        traceback.print_exc()
        return Response({'error': str(e)}, status=500)


# 유저 선호 장르 영화 
@api_view(['GET'])
@permission_classes([AllowAny])  # Allow any so that we can check inside manually
def preferred_movies(request):
    user = request.user

    # 로그인한 경우 + 인증됨
    if user.is_authenticated:
        genres = user.usergenre_set.values_list('genre', flat=True)
        movies = Movie.objects.filter(genres__in=genres).distinct().order_by('?')[:40]
    else:
        # ✅ 비로그인: pk가 40 이상 200 이하인 영화 중에서 랜덤 40개
        candidate_ids = Movie.objects.filter(id__gte=40, id__lte=200).values_list('id', flat=True)
        selected_ids = random.sample(list(candidate_ids), min(len(candidate_ids), 40))
        movies = Movie.objects.filter(id__in=selected_ids)

    serializer = MovieSerializer(movies, many=True)
    return Response(serializer.data)