from django.urls import path
from . import views
from django.urls import path
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
    TokenBlacklistView,
)
from .views import GoogleLoginView, GoogleSocialSignupView, MyProfileView, SignupView, follow_toggle, UpdateProfileImageView, my_follow_list, check_email_duplicate, UserProfileView, kakao_login,kakao_social_signup, NicknameUpdateView

app_name = 'accounts'
urlpatterns = [
    path('user/', views.CurrentUserView.as_view(), name='current-user'),
    path('signup/', SignupView.as_view(), name='signup'),
    path('<int:user_id>/follow/', views.follow_toggle, name='follow-toggle'),
    path('login/', TokenObtainPairView.as_view(), name='token_obtain_pair'),       # 로그인
    path('token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),      # 토큰 갱신
    path('logout/', TokenBlacklistView.as_view(), name='token_blacklist'),         # 로그아웃 (refresh 삭제)
    path('google/login/', GoogleLoginView.as_view(), name='google_login'),
    path('google/signup/', GoogleSocialSignupView.as_view(), name='google_signup'),
    path('mypage/', MyProfileView.as_view(), name='my-profile'),
    path('mypage/profile-image/', UpdateProfileImageView.as_view(), name='update-profile-image'),
    path('mypage/follows/', my_follow_list),
    path('check-email/', check_email_duplicate, name='check-email'),
    path('<int:user_id>/profile/', UserProfileView.as_view(), name='user-profile'),
    path('kakao/login/', kakao_login),
    path('kakao/signup/', kakao_social_signup),
    path('update-nickname/', NicknameUpdateView.as_view(), name='update-nickname'),


    
]