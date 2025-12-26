<template>
  <div v-if="movie">
    <!-- ✅ 상단 배경 이미지 섹션 -->
    <div class="movie-hero" :style="{ backgroundImage: `url(${movie.backdrop_url})` }">
      <div class="hero-content">
        <div class="left-info">
          <h1 class="movie-title">{{ movie.title }}</h1>
          <p class="movie-meta">
            {{ movie.genres.map(g => g.name).join(' / ') }} · {{ movie.runtime }}분
          </p>
        </div>
        <div class="ott-icons" v-if="movie.available_ott">
          <img
            v-for="provider in filteredOttProviders"
            :key="provider"
            :src="getOttImagePath(provider)"
            :alt="provider"
            class="ott-icon"
          />
        </div>
      </div>
    </div>

    <!-- 영화 포스터 + 줄거리 + 좋아요 + 리뷰 작성 -->
    <div class="movie-body">
      <img :src="movie.poster_url" alt="poster" class="movie-poster" />
      <div class="movie-info">
        <p class="overview">
          {{ movie.overview && movie.overview.trim() !== '' 
            ? movie.overview 
            : "줄거리 정보는 추후 업데이트될 예정입니다." }}
        </p>
                
            <!-- 버튼들 -->
        <div style="display: flex; gap: 10px; margin-bottom: 1rem;">
          <button @click="toggleLike" :disabled="likeLoading" class="like-btn">
            {{ liked ? '💖 좋아요 취소' : '🤍 좋아요' }}
          </button>

          <button @click="handleAiModal" :disabled="aiLoading" class="ai-btn">
            {{ aiReview ? '🔁 다시 요약' : '🧠 AI 요약' }}
          </button>
        </div>
            <!-- AI 요약 -->
        <div class="modal-overlay" v-if="showAiModal" @click.self="showAiModal = false">
          <div class="modal-content">
            <button class="close-btn" @click="showAiModal = false">닫기</button>
            <h3>✨ AI가 쓴 리뷰</h3>
            <p v-if="aiLoading">요약 생성 중...</p>
            <p v-else-if="aiReview">{{ aiReview }}</p>
            <p v-else class="error">❌ 요약을 불러오는 데 실패했어요.</p>
          </div>
        </div>

        <!-- ✅ 리뷰 작성 -->
        <RatingForm
          :movie-db-id="movie?.id"
          :has-my-review="hasMyReview"
          @submitted="onRatingSubmitted"
        />
      </div>
    </div>

    <!-- ✅ 리뷰 리스트 -->
    <div class="movie-ratings">
      <RatingList ref="ratingListRef" :movie-db-id="movie?.id" />
    </div>
  </div>
  <div v-else>
    <p>영화 정보를 불러오는 중입니다...</p>
  </div>
</template>

<script setup>
import { ref, onMounted, watch, nextTick } from 'vue'
import { useRoute } from 'vue-router'
import axios from '@/axios'
import RatingForm from '@/components/movies/RatingForm.vue'
import RatingList from '@/components/movies/RatingList.vue'

const route = useRoute()
const movie = ref(null)
const liked = ref(false)
const likeLoading = ref(false)
const hasMyReview = ref(false)
const tmdbId = route.params.id
const ratingListRef = ref(null)

const ottList = ['Netflix', 'Disney Plus', 'Watcha', 'wavve']
const filteredOttProviders = ref([])

const aiReview = ref('')
const aiLoading = ref(false)
const showAiModal = ref(false)

defineProps(['aiReview', 'aiLoading'])
defineEmits(['close'])

const handleAiModal = async () => {
  showAiModal.value = true
  aiReview.value = ''
  aiLoading.value = true

  try {
    const res = await axios.post('http://127.0.0.1:8000/api/movies/ai-review/', {
      overview: movie.value.overview,
      genres: movie.value.genres.map(g => g.name),
    })
    aiReview.value = res.data.ai_review
  } catch (err) {
    console.error('AI 요약 실패', err)
  } finally {
    aiLoading.value = false
  }
}



onMounted(async () => {
  try {
    const res = await fetch(`http://127.0.0.1:8000/api/movies/${tmdbId}/`)
    movie.value = await res.json()
    console.log('🎬 movie:', movie.value)

    // OTT 필터링
    if (movie.value.available_ott) {
      filteredOttProviders.value = ottList.filter(p =>
        movie.value.available_ott.toLowerCase().includes(p.toLowerCase())
      )
    }

    const token = localStorage.getItem('access_token')
    if (token) {
      const likedRes = await axios.get(
        `http://127.0.0.1:8000/api/movies/${tmdbId}/is-liked/`
      )
      liked.value = likedRes.data.liked

      const myEmail = localStorage.getItem('user_email')
      if (myEmail) {
        const ratingRes = await axios.get(
          `http://127.0.0.1:8000/api/movies/${tmdbId}/ratings/`
        )
        hasMyReview.value = ratingRes.data.some(r => r.user_email === myEmail)
      }
    }
  } catch (err) {
    console.error('데이터 불러오기 실패', err)
  }
})

const onRatingSubmitted = async () => {
  const myEmail = localStorage.getItem('user_email')

  // 1. hasMyReview 갱신
  const res = await axios.get(
    `http://127.0.0.1:8000/api/movies/${movie.value.id}/ratings/`
  )
  hasMyReview.value = res.data.some(r => r.user_email === myEmail)

  // 2. 자식 컴포넌트에서 새로 리뷰 목록 불러오기
  await nextTick()
  if (ratingListRef.value?.fetchRatings) {
    await ratingListRef.value.fetchRatings()
  }
}

const toggleLike = async () => {
  likeLoading.value = true
  try {
    const res = await axios.post(
      `http://127.0.0.1:8000/api/movies/${tmdbId}/like/`,
      {},
      {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
      }
    )
    liked.value = res.data.liked
  } catch (err) {
    console.error('좋아요 요청 실패', err)
  } finally {
    likeLoading.value = false
  }
}

const getOttImagePath = (provider) => {
  const map = {
    'Netflix': new URL('@/assets/images/Netflix.png', import.meta.url).href,
    'Disney Plus': new URL('@/assets/images/disney.png', import.meta.url).href,
    'Watcha': new URL('@/assets/images/watcha.png', import.meta.url).href,
    'wavve': new URL('@/assets/images/wavve.png', import.meta.url).href,
  }
  return map[provider] || ''
}
</script>

<style scoped>
.movie-hero {
  background-size: cover;
  background-position: center;
  background-repeat: no-repeat;
  height: 70vh;
  display: flex;
  align-items: flex-end;
  padding: 60px 40px;
  color: white;
  position: relative;
}

.hero-content {
  display: flex;
  justify-content: space-between;
  width: 100%;
}
.left-info {
  max-width: 60%;
}
.movie-title {
  font-size: 2.5rem;
  font-weight: bold;
  margin-bottom: 10px;
}
.movie-meta {
  font-size: 1.2rem;
}
.ott-icons {
  display: flex;
  gap: 10px;
  align-items: center;
}
.ott-icon {
  width: 80px;
  height: 80px;
  object-fit: contain;
}

.movie-body {
  display: flex;
  gap: 40px;
  padding: 60px 40px;
  align-items: flex-end;
  justify-content: flex-start;
}

.movie-poster {
  width: 320px;
  height: auto;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  margin-left: 60px;
}

.movie-info {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}

.overview {
  width: 100%;
  margin-bottom: 1.5rem;
  font-size: 1rem;
  line-height: 1.6;
  text-align: left;
}

.like-btn {
  font-size: 0.95rem;
  padding: 8px 14px;
  max-width: 140px;
  border-radius: 6px;
  border: 0.5px solid #888;
}

.like-btn:hover {
  border-color: #8B2A15;
  background: #fff5f5;
}

.like-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.movie-ratings {
  padding: 0 40px;
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100vw;
  height: 100vh;
  background-color: rgba(0,0,0,0.5);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 999;
  pointer-events: auto
}
.modal-content {
  background: #fffef9;
  width: 500px;
  max-width: 90%;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 0 12px rgba(0, 0, 0, 0.25);
}
.ai-btn {
  font-size: 0.95rem;
  padding: 8px 14px;
  max-width: 140px;
  border-radius: 6px;
  border: 0.5px solid #888;
}

.ai-btn:hover {
  border-color: #8B2A15;
  background: #fff5f5;
}

.ai-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.close-btn {
  float: right;
  background: none;
  border: none;
  font-size: 1rem;
  color: #999;
  cursor: pointer;
}
.error {
  color: #e63946;
}


</style>

