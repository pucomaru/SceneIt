from django.shortcuts import render, redirect
from rest_framework.generics import CreateAPIView
from .serializers import UserSignupSerializer, NicknameUpdateSerializer
from django.contrib.auth import get_user_model
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Follow, User
from django.shortcuts import get_object_or_404
from rest_framework.views import APIView
from .serializers import UserSignupSerializer
from allauth.socialaccount.providers.google.views import GoogleOAuth2Adapter
from dj_rest_auth.registration.views import SocialLoginView
import requests 
from rest_framework_simplejwt.tokens import RefreshToken  
from .models import UserGenre  
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Follow
from .serializers import MyProfileSerializer, SimpleUserSerializer, CustomUserSerializer
from rest_framework.parsers import MultiPartParser
from rest_framework.decorators import api_view, permission_classes
from movies.models import Movie, Rating 
from movies.serializers import MovieListSerializer, RatingSerializer

from rest_framework.permissions import AllowAny

User = get_user_model()

# 회원 가입
class SignupView(APIView):
    def post(self, request):
        print("🔥 받은 데이터:", request.data)  # 요청 데이터 출력

        serializer = UserSignupSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            return Response({"message": "회원가입 성공"}, status=201)
        else:
            print("❌ 유효성 검사 실패:", serializer.errors)
            return Response(serializer.errors, status=400)


# 팔로우 버튼
@api_view(['POST'])
def follow_toggle(request, user_id):
    current_user = request.user
    target_user = get_object_or_404(User, id=user_id)

    if current_user == target_user:
        return Response({"error": "자기 자신을 팔로우할 수 없습니다."}, status=400)

    follow_relation, created = Follow.objects.get_or_create(follower=current_user, following=target_user)

    if not created:
        follow_relation.delete()
        return Response({"followed": False})
    return Response({"followed": True})


# 구글 로그인 
# accounts/views.py - GoogleLoginView

class GoogleLoginView(APIView):
    def post(self, request):
        access_token = request.data.get('access_token')
        if not access_token:
            return Response({'detail': '토큰이 없습니다.'}, status=400)

        # 구글 사용자 정보 요청
        google_info_url = f'https://www.googleapis.com/oauth2/v3/userinfo?access_token={access_token}'
        res = requests.get(google_info_url)
        if res.status_code != 200:
            return Response({'detail': '구글 인증 실패'}, status=400)

        user_data = res.json()
        email = user_data.get('email')
        sub = user_data.get('sub')

        try:
            # ✅ 이미 가입된 경우 바로 로그인 처리
            user = User.objects.get(email=email)

            refresh = RefreshToken.for_user(user)
            return Response({
                'already_registered': True,
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
                "username": user.username,
                'user_id': user.id
            }, status=200)

        except User.DoesNotExist:
            # ✅ 가입 안 된 경우: 추가 정보 입력 화면으로 이동
            return Response({
                'already_registered': False,
                'google_access_token': access_token
            }, status=200)


# 구글로 회원가입
class GoogleSocialSignupView(APIView):
    def post(self, request):
        access_token = request.data.get('access_token')
        gender = request.data.get('gender')
        birth_date = request.data.get('birth_date')
        genres = request.data.get('genres', [])

        # 구글 사용자 정보 가져오기
        google_info_url = f'https://www.googleapis.com/oauth2/v3/userinfo?access_token={access_token}'
        res = requests.get(google_info_url)
        if res.status_code != 200:
            return Response({'detail': '구글 인증 실패'}, status=400)

        user_data = res.json()
        email = user_data.get('email')
        sub = user_data.get('sub')

        # 이미 가입된 이메일이라면 에러
        if User.objects.filter(email=email).exists():
            return Response({'detail': '이미 가입된 계정입니다.'}, status=400)

        # username은 고유한 구글 sub 기반
        username = f'google_{sub[:10]}'

        user = User.objects.create_user(
            username=username,
            email=email,
            password=None,
            gender=gender,
            birth_date=birth_date,
            social_login_type='google',
            nickname=username,

        )

        # 선호 장르 저장
        for genre_id in genres:
            UserGenre.objects.create(user=user, genre_id=genre_id)

        # JWT 토큰 발급
        refresh = RefreshToken.for_user(user)
        return Response({
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            "username": user.username,
            'user_id': user.id
        }, status=201)

# 마이페이지
class MyProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        follower_count = Follow.objects.filter(following=user).count()
        following_count = Follow.objects.filter(follower=user).count()

        serializer = MyProfileSerializer(request.user, context={'request': request})
        return Response({
            'user': serializer.data,
            'follower_count': follower_count,
            'following_count': following_count,
        })
    
# 프로필 사진 업데이트
class UpdateProfileImageView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser]

    def patch(self, request):
        user = request.user
        profile_image = request.FILES.get('profile_image')

        if profile_image:
            user.profile_image = profile_image
            user.save()
            return Response({'profile_image_url': user.profile_image.url})
        return Response({'detail': '이미지 없음'}, status=400)
    

# 팔로우, 팔로잉 리스트 확인 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_follow_list(request):
    user = request.user
    follow_type = request.GET.get('type')  # 'followers' or 'followings'

    if follow_type == 'followers':
        users = user.follower_set.all().values_list('follower', flat=True)
    elif follow_type == 'followings':
        users = user.following_set.all().values_list('following', flat=True)
    else:
        return Response({'error': '유효하지 않은 type입니다.'}, status=400)

    from django.contrib.auth import get_user_model
    User = get_user_model()
    user_list = User.objects.filter(id__in=users)
    serializer = SimpleUserSerializer(user_list, many=True)
    return Response(serializer.data)

# 현재 로그인한 유저 정보 확인
class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        serializer = CustomUserSerializer(request.user)
        return Response(serializer.data)
    

# 가입된 이메일인지 체크
@api_view(['POST'])
def check_email_duplicate(request):
    email = request.data.get('email')
    if not email:
        return Response({'error': '이메일이 제공되지 않았습니다.'}, status=400)

    exists = User.objects.filter(email=email).exists()
    return Response({'exists': exists})


# 다른사람프로필보기
# accounts/views.py

from movies.models import MovieLike
from movies.serializers import SimpleMovieSerializer, RatingSerializer

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)

        follower_count = Follow.objects.filter(following=user).count()
        following_count = Follow.objects.filter(follower=user).count()
        is_following = Follow.objects.filter(follower=request.user, following=user).exists()

        liked_movies = Movie.objects.filter(movielike__user=user)
        liked_movies_serializer = SimpleMovieSerializer(liked_movies, many=True)

        reviews = Rating.objects.filter(user=user).order_by('-created_at')
        review_serializer = RatingSerializer(reviews, many=True)

        serializer = MyProfileSerializer(user, context={'request': request})
        return Response({
            'user': serializer.data,
            'follower_count': follower_count,
            'following_count': following_count,
            'is_following': is_following,
            'liked_movies': liked_movies_serializer.data,
            'reviews': review_serializer.data,
        })

# 카카오 로그인
@api_view(['POST'])
@permission_classes([AllowAny])
def kakao_login(request):
    access_token = request.data.get('access_token')
    if not access_token:
        return Response({'error': 'access_token is required'}, status=400)

    kakao_url = "https://kapi.kakao.com/v2/user/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    kakao_response = requests.get(kakao_url, headers=headers)

    if kakao_response.status_code != 200:
        return Response({'error': 'Invalid Kakao token'}, status=400)

    kakao_user = kakao_response.json()
    kakao_id = kakao_user.get("id")
    kakao_account = kakao_user.get("kakao_account", {})
    username = f'kakao_{kakao_id}'

    try:
        user = User.objects.get(username=username)
        # ✅ 기존 유저면 로그인 처리
        refresh = RefreshToken.for_user(user)
        return Response({
            'already_registered': True,
            'access_token': str(refresh.access_token),
            'refresh_token': str(refresh),
            'username': user.username,
            'user_id': user.id
        }, status=200)
    
    except User.DoesNotExist:
        # ✅ 신규 유저면 프론트에 안내 → 추가 정보 입력하라고
        return Response({
            'already_registered': False,
            'kakao_access_token': access_token
        }, status=200)
    
# 카카오 회원가입 
@api_view(['POST'])
@permission_classes([AllowAny])
def kakao_social_signup(request):
    access_token = request.data.get('access_token')
    gender = request.data.get('gender')
    birth_date = request.data.get('birth_date')
    genres = request.data.get('genres', [])

    # 카카오 유저 정보 조회
    kakao_url = "https://kapi.kakao.com/v2/user/me"
    headers = {"Authorization": f"Bearer {access_token}"}
    kakao_response = requests.get(kakao_url, headers=headers)

    if kakao_response.status_code != 200:
        return Response({'detail': '카카오 인증 실패'}, status=400)

    kakao_user = kakao_response.json()
    kakao_id = kakao_user.get("id")
    kakao_account = kakao_user.get("kakao_account", {})
    username = f'kakao_{kakao_id}'

    # 중복 이메일 방지
    if User.objects.filter(username=username).exists():
        return Response({'detail': '이미 가입된 계정입니다.'}, status=400)

    # username은 고유하게 생성
    username = f'kakao_{kakao_id}'

    # 페이크이메일
    email = f'kakao_{kakao_id}@kakao.fake'

    # 유저 생성
    user = User.objects.create_user(
        username=username,
        email=email,
        password=None,
        gender=gender,
        birth_date=birth_date,
        social_login_type='kakao',
        nickname=username
    )

    # 선호 장르 저장
    for genre_id in genres:
        UserGenre.objects.create(user=user, genre_id=genre_id)

    # JWT 발급
    refresh = RefreshToken.for_user(user)
    return Response({
        'access_token': str(refresh.access_token),
        'refresh_token': str(refresh),
        'username': user.username
    }, status=201)

class NicknameUpdateView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user = request.user
        serializer = NicknameUpdateSerializer(user, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({'message': '닉네임이 변경되었습니다.'}, status=200)
        return Response(serializer.errors, status=400)