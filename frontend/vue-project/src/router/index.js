import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '@/views/HomeView.vue'
import MovieListView from '@/views/MovieListView.vue'
import MovieGenreMapView from '@/views/MovieGenreMapView.vue'
import MovieDetailView from '@/views/MovieDetailView.vue'
import RecommendView from '@/views/RecommendView.vue'
import MyPageView from '@/views/MyPageView.vue'
import LoginView from '@/views/LoginView.vue'
import SignupView from '@/views/SignupView.vue'
import PlusSignupView from '@/views/PlusSignupView.vue'
import SearchResultView from '@/views/SearchResultView.vue'
import UserFollowList from '@/components/users/UserFollowList.vue'
import LikeMovieListView from '@/views/LikeMovieListView.vue'
import CommunityPageview from '@/views/CommunityPageview.vue'
import PostCreate from '@/components/community/PostCreate.vue'
import PostDetail from '@/components/community/PostDetail.vue'
import MovieGallery from '@/views/MovieGallery.vue'
import RecommendResultView from '@/views/RecommendResultView.vue'
import WeatherRecommendView from '@/views/WeatherRecommendView.vue'
import CinematicNarration from '@/components/ai/CinematicNarration.vue'
import KakaoSignupView from '@/views/KakaoSignupView.vue'

const routes = [
  { path: '/', name: 'home', component: HomeView },
  { path: '/movies', name: 'MovieList', component: MovieListView},
  { path: '/genre-map', name: 'genreMap', component: MovieGenreMapView },
  { path: '/movie/:id', name: 'movieDetail', component: MovieDetailView },
  { path: '/recommend/genre', name: 'recommend', component: RecommendView },
  { path: '/mypage', name: 'mypage', component: MyPageView },
  { path: '/login', name: 'login', component: LoginView },
  { path: '/signup', name: 'signup', component: SignupView },
  { path: '/plus-signup', name: 'plus-signup', component: PlusSignupView},
  { path: '/search', name: 'search', component : SearchResultView},
  { path: '/follow-list', name: 'UserFollowList', component: UserFollowList},
  { path: '/like-list', name: 'LikeMovieList', component: LikeMovieListView},
  { path: '/community', name: 'CommunityPage', component: CommunityPageview},
  { path: '/community/create', name: 'PostCreate', component: PostCreate},
  { path: '/community/:id', name: 'PostDetail',component: PostDetail},
  { path: '/gallery', name: 'MovieGallery', component: MovieGallery,},
  { path: '/recommend/genre/result',name: 'recommendResult',component: RecommendResultView},
  { path: '/recommend/weather',name: 'WeatherRecommendView',component: WeatherRecommendView},
  { path: '/ai',name: 'cinematic-ai', component: CinematicNarration,},
  { path: '/kakao-signup', name: 'kakaoSignup', component: KakaoSignupView,}
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
