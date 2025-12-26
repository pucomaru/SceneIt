<!-- mypageview.vue -->
<template>
    <div class="mypage-wrapper">
      <!-- 프로필 카드 (내 정보니까 수정 가능) -->
      <UserProfile
        v-if="user"
        :user="user"
        :follower-count="followerCount"
        :following-count="followingCount"
        :is-me="true"
        :is-following-init="false"
      />
  
      <!-- 탭 버튼 -->
      <div class="tab-menu">
        <button
          v-for="tab in tabs"
          :key="tab"
          :class="{ active: currentTab === tab }"
          @click="currentTab = tab"
        >
          {{ tab }}
        </button>
      </div>
        <!-- 좋아요한 영화 -->
        <div v-if="currentTab === '좋아요한 영화'" class="tab-content movie-grid">
        <!-- <h3>🎬 좋아요한 영화</h3> -->
        <div v-if="likedMovies.length === 0">좋아요한 영화가 없습니다.</div>
        <div class="movie-card" v-for="movie in likedMovies" :key="movie.id" @click="goToMovieDetail(movie.tmdb_id)">
            <img :src="movie.poster_url" alt="poster" />
            <!-- <p>{{ movie.title }}</p> -->
        </div>
        </div>

        <!-- 작성한 글 -->
        <div v-if="currentTab === '내가 쓴 글'" class="tab-content">
            <h3>내가 쓴 게시글</h3>
            <ul>
            <li v-for="post in posts" :key="post.id" @click="goToDetail(post.id)" style="cursor: pointer;">
                <strong>{{ post.title }}</strong> 
                <!-- - {{ post.created_at }} -->
            </li>
            </ul>
        </div>
    
        <!-- 작성한 댓글 -->
        <div v-if="currentTab === '내가 쓴 댓글'" class="tab-content">
            <h3>내가 쓴 댓글</h3>
            <ul>
            <li v-for="comment in comments" :key="comment.id" @click="goToDetail(comment.post_id)" style="cursor: pointer;">
                "{{ comment.content }}" (글 제목: {{ comment.post_title }})
            </li>
            </ul>
        </div>
    
        <!-- 좋아요한 글 -->
        <div v-if="currentTab === '좋아요한 글'" class="tab-content">
            <h3>좋아요한 글</h3>
            <ul>
            <li v-for="post in likedPosts" :key="post.id" @click="goToDetail(post.id)" style="cursor: pointer;">
                <strong>{{ post.title }}</strong>
                 <!-- - {{ post.created_at }} -->
            </li>
            </ul>
        </div>

        <!-- 작성한 리뷰 -->
        <div v-if="currentTab === '내가 쓴 리뷰'" class="tab-content">
          <h3>내가 쓴 리뷰</h3>
          <div v-if="myReviews.length === 0">아직 작성한 리뷰가 없습니다.</div>
          <ul v-else class="review-list">
            <li v-for="review in myReviews" :key="review.id" @click="goToMovieDetail(review.movie_id)" style="cursor: pointer;">
              <strong>{{ review.movie_title }}</strong> 
              <!-- - {{ review.content }} -->
            </li>
          </ul>
        </div>


    <!-- <p style="color:white;">[디버그] 현재 currentTab 값: "{{ currentTab }}"</p> -->
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue'
  import axios from '@/axios'
  import { useRouter } from 'vue-router'
  import UserProfile from '@/components/users/UserProfile.vue'
  
  const user = ref(null)
  const followerCount = ref(0)
  const followingCount = ref(0)
  const posts = ref([])
  const comments = ref([])
  const likedPosts = ref([])
  const likedMovies = ref([])
  const myReviews = ref([])
  const goToMovieDetail = (id) => {
    router.push(`/movie/${id}`)
    }
  const goToDetail = (postId) => {
    router.push({ name: 'CommunityPage', query: { post: postId } })
    }
  const tabs = ['좋아요한 영화','내가 쓴 리뷰', '내가 쓴 글', '내가 쓴 댓글', '좋아요한 글']
  const currentTab = ref('좋아요한 영화')

  const router = useRouter()
  
  onMounted(async () => {
    try {
      const token = localStorage.getItem('access_token')
      //localStorage.getItem('access_token')
      if (!token) {
        alert('로그인이 필요합니다!')
        router.push('/login')
        return
}
  
      const [profileRes, activityRes, movieRes, reviewRes] = await Promise.all([
        axios.get('/api/accounts/mypage/', {
          headers: { Authorization: `Bearer ${token}` },
        }),
        axios.get('/api/community/my-activity/', {
          headers: { Authorization: `Bearer ${token}` },
        }),
        axios.get('/api/movies/liked/', {
        headers: { Authorization: `Bearer ${token}` },
        }),
        axios.get('/api/movies/reviews/', {
        headers: { Authorization: `Bearer ${token}` },
        }),
      ])
  
      user.value = profileRes.data.user
      followerCount.value = profileRes.data.follower_count
      followingCount.value = profileRes.data.following_count
  
      posts.value = activityRes.data.my_posts
      comments.value = activityRes.data.my_comments
      likedPosts.value = activityRes.data.liked_posts
      likedMovies.value = movieRes.data.movies
      myReviews.value = reviewRes.data.reviews

    } catch (err) {
      console.error('❌ 마이페이지 데이터 불러오기 실패:', err)
    }
  })
  </script>
  
<style>
  html, body, #app {
    height: 100%;
    margin: 0;
    padding: 0;
  }
</style>

<style scoped>
.mypage-wrapper {
  background-color: #DCDCDC;
  min-height: 100vh;
  margin: 0 auto;
  padding: 50px 20px 60px;
  font-family: 'Poppins', sans-serif;
  color: #1f1f1f;
}

/* 사용자 이름 + 팔로워 정보 중앙 정렬 */
.mypage-wrapper h1, .mypage-wrapper p {
  text-align: center;
  margin: 4px 0;
}

/* 탭 메뉴 */
.tab-menu {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 40px;
  margin: 40px 0 20px;
  font-family: 'Poppins', sans-serif;
  font-size: 15px;
  font-weight: 700;
}

.tab-menu button {
  background: none;
  border: none;
  padding: 8px 12px;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: border-color 0.3s, font-weight 0.3s;
  color: #444;
}

.tab-menu button:hover {
  color: #000;
}

.tab-menu button.active {
  border-bottom: 2px solid #000;
  font-weight: 600;
  color: #000;
}

/* 콘텐츠 공통 영역 */
.tab-content {
  margin-top: 30px;
  padding: 0 20px;
}

/* 게시글, 댓글, 좋아요한 글 */
.tab-menu {
  position: relative;
  display: flex;
  justify-content: center;
  gap: 60px;
  margin-top: 40px;
  margin-bottom: 30px;
  font-family: 'Poppins', sans-serif;
  font-size: 15px;
  font-weight: 900;
  color: #444;
}

.tab-menu::before {
  content: '';
  position: absolute;
  top: -12px;
  left: 0;
  width: 100%;
  height: 1px;
  background-color: #ccc;
}

.tab-menu button {
  background: none;
  border: none;
  padding: 8px 4px;
  border-bottom: 2px solid transparent;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-menu button.active {
  border-bottom: 2px solid black;
  font-weight: bold;
}


/* 좋아요한 영화 */
.movie-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 24px;
  justify-content: center;
  padding: 20px 0;
}

.movie-card {
  width: 180px;
  border-radius: 16px;
  overflow: hidden;
  background: white;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s ease;
}

.movie-card:hover {
  transform: translateY(-5px);
}

.movie-card img {
  width: 100%;
  height: 270px;
  object-fit: cover;
  display: block;
}

.movie-card p {
  margin: 12px;
  font-size: 14px;
  text-align: center;
  font-weight: 500;
  color: #222;
}

/* 반응형 대응 */
@media (max-width: 600px) {
  .tab-menu {
    gap: 20px;
    font-size: 14px;
  }

  .movie-card img {
    height: 200px;
  }
}

</style>
  