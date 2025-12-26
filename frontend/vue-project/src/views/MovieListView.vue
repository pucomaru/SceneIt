<template>
  <div class="movie-list-container">
    <!-- 검색창 -->
    <div class="search-bar">
      <input
        type="text"
        v-model="query"
        @keyup.enter="goToSearch"
        placeholder="Search"
      />
    </div>

    <!-- 상단: 인기 영화 -->
    <h2 class="section-title">Top Movies of the Week</h2>
    <div class="carousel-wrapper" v-for="(row, rowIndex) in movieRows" :key="rowIndex">
      <div class="carousel" @mouseenter="hoveredRow = rowIndex" @mouseleave="hoveredRow = null">
        <button
          v-if="hoveredRow === rowIndex && currentSlide[rowIndex] > 0"
          class="arrow left"
          @click="prevSlide(rowIndex)"
        >‹</button>
        <div class="carousel-inner">
          <div
            class="carousel-track"
            :style="{ transform: `translateX(-${currentSlide[rowIndex] * 100}%)` }"
          >
            <div
              class="poster"
              v-for="movie in row"
              :key="movie.tmdb_id"
              @click="goToDetail(movie.tmdb_id)"
              @mouseenter="handleMouseEnter(movie.title)"
              @mouseleave="handleMouseLeave"
            >
              <img :src="movie.poster_url" :alt="movie.title" />
            </div>
          </div>
        </div>
        <button
          v-if="hoveredRow === rowIndex && currentSlide[rowIndex] < maxSlide"
          class="arrow right"
          @click="nextSlide(rowIndex)"
        >›</button>
      </div>
    </div>

    <!-- 하단: 선호 장르 추천 -->
    <h2 class="section-title">Recommended For You</h2>
    <div class="carousel-wrapper" v-for="(row, rowIndex) in preferredRows" :key="'preferred-' + rowIndex">
      <div class="carousel" @mouseenter="hoveredRow = rowIndex + 2" @mouseleave="hoveredRow = null">
        <button
          v-if="hoveredRow === rowIndex + 2 && currentSlide[rowIndex + 2] > 0"
          class="arrow left"
          @click="prevSlide(rowIndex + 2)"
        >‹</button>
        <div class="carousel-inner">
          <div
            class="carousel-track"
            :style="{ transform: `translateX(-${currentSlide[rowIndex + 2] * 100}%)` }"
          >
            <div
              class="poster"
              v-for="movie in row"
              :key="movie.tmdb_id"
              @click="goToDetail(movie.tmdb_id)"
              @mouseenter="handleMouseEnter(movie.title)"
              @mouseleave="handleMouseLeave"
            >
              <img :src="movie.poster_url" :alt="movie.title" />
            </div>
          </div>
        </div>
        <button
          v-if="hoveredRow === rowIndex + 2 && currentSlide[rowIndex + 2] < maxSlide"
          class="arrow right"
          @click="nextSlide(rowIndex + 2)"
        >›</button>
      </div>
    </div>
  </div>

  <div v-if="trailerVideoId" class="trailer-modal">
    <div class="modal-overlay" @click="closeTrailerModal"></div>
    <div class="modal-content">
      <iframe
        width="560"
        height="315"
        :src="`https://www.youtube.com/embed/${trailerVideoId}?autoplay=1`"
        frameborder="0"
        allow="autoplay; encrypted-media"
        allowfullscreen
      ></iframe>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const query = ref('')
const hoveredRow = ref(null)
const trailerVideoId = ref(null)
const movies = ref([])
const preferredMovies = ref([])
const currentSlide = ref([0, 0, 0, 0]) // 상단 2줄 + 하단 2줄
const moviesPerRow = 40
const moviesPerSlide = 6
let trailerTimeout = null

console.log(movies)
console.log(preferredMovies)

const handleMouseEnter = (title) => {
  trailerTimeout = setTimeout(() => {
    hoveredMovieTitle.value = title
    fetchTrailer(title)
  }, 1000)
}

const handleMouseLeave = () => {
  clearTimeout(trailerTimeout)
}

const closeTrailerModal = () => {
  trailerVideoId.value = null
  clearTimeout(trailerTimeout)
}

const hoveredMovieTitle = ref(null)

const fetchTrailer = async (title) => {
  try {
    const res = await fetch('/api/movies/youtube-trailer/?query=' + encodeURIComponent(title))
    const data = await res.json()
    if (data.videoId) {  // ✅ videoId로 체크
      trailerVideoId.value = data.videoId
    } else {
      trailerVideoId.value = null
    }
  } catch (err) {
    console.error('예고편 검색 실패:', err)
  }
}

const getPreferredMovies = async () => {
  try {
    const token = localStorage.getItem('access_token')
    const headers = token ? { Authorization: `Bearer ${token}` } : {}

    const res = await fetch('http://127.0.0.1:8000/api/movies/preferred/', {
      headers
    })
    preferredMovies.value = await res.json()
  } catch (err) {
    console.error('선호 장르 영화 로딩 실패:', err)
  }
}

onMounted(async () => {
  try {
    const res = await fetch('http://127.0.0.1:8000/api/movies/')
    movies.value = await res.json()
    await getPreferredMovies()
  } catch (err) {
    console.error('영화 데이터를 불러오는 데 실패했습니다.', err)
  }
})

const goToSearch = () => {
  if (query.value.trim()) {
    router.push({ name: 'search', query: { query: query.value.trim() } })
  }
}

const goToDetail = (tmdbId) => {
  router.push({ name: 'movieDetail', params: { id: tmdbId } })
}

const movieRows = computed(() => {
  const first = movies.value.slice(0, moviesPerRow / 2)
  const second = movies.value.slice(moviesPerRow / 2, moviesPerRow)
  return [first, second]
})

const preferredRows = computed(() => {
  const first = preferredMovies.value.slice(0, 20)
  const second = preferredMovies.value.slice(20, 40)
  return [first, second]
})

const maxSlide = computed(() => {
  return Math.floor((moviesPerRow / 2) / moviesPerSlide)
})

const nextSlide = (rowIndex) => {
  if (currentSlide.value[rowIndex] < maxSlide.value) {
    currentSlide.value[rowIndex]++
  }
}

const prevSlide = (rowIndex) => {
  if (currentSlide.value[rowIndex] > 0) {
    currentSlide.value[rowIndex]--
  }
}
</script>

<style scoped>
.movie-list-container {
  padding: 0px;
  background-color: #DCDCDC;
}
.search-bar {
  display: flex;
  justify-content: center;
  margin-bottom: 30px;
}
.search-bar input {
  width: 300px;
  padding: 10px;
  border-radius: 10px;
  border: 1.5px solid #ccc;
}
input:focus {
  outline: none;
  border-color: #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}
.section-title {
  font-size: 1rem;
  font-weight: 500;
  color: #666;
  padding-left: 40px;
  margin-bottom: 10px;
  margin-top: 100px
}
.carousel-wrapper {
  margin: 10px 0;
  position: relative;
}
.carousel {
  position: relative;
  display: flex;
  align-items: center;
  overflow: hidden;
  padding: 0;
}
.carousel-inner {
  overflow: hidden;
  width: 100%;
}
.carousel-track {
  display: flex;
  transition: transform 0.5s ease;
}
.poster {
  min-width: 280px;
  height: 420px;
  margin-right: 20px;
  background-color: #ccc;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
}
.poster img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.arrow {
  position: absolute;
  top: 50%;
  transform: translateY(-50%);
  background-color: rgba(255, 255, 255, 0.7);
  border: none;
  font-size: 2rem;
  cursor: pointer;
  padding: 0.3em 0.6em;
  border-radius: 50%;
  z-index: 1;
}
.arrow.left {
  left: 10px;
}
.arrow.right {
  right: 10px;
}
.trailer-modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: 999;
}
.modal-overlay {
  position: absolute;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
}
.modal-content {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  background: #000;
  padding: 10px;
  border-radius: 10px;
}
</style>