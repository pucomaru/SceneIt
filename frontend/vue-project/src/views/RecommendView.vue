<template>
  <div class="recommend-container">
    <!-- 제목 -->
    <h2 class="recommend-title">You might like...</h2>

    <!-- 검색창 -->
    <div class="search-bar">
      <input
        type="text"
        v-model="query"
        @keyup.enter="searchMovies"
        placeholder="영화를 검색해보세요."
      />
      <button @click="searchMovies" class="search-button">🔍</button>
    </div>

    <!-- 선택된 영화 카드 -->
    <div class="selected-movies">
      <div
        class="movie-card"
        v-for="(movie, index) in selectedMovies"
        :key="index"
      >
        <img :src="movie.poster_url" alt="poster" v-if="movie" />
        <button class="remove-btn" @click="removeMovie(index)">×</button>
      </div>

      <!-- 빈 칸 -->
      <div
        class="movie-card"
        v-for="n in (3 - selectedMovies.length)"
        :key="'empty' + n"
      >
        <div class="empty-placeholder">+</div>
      </div>
    </div>

    <!-- 추천 버튼 -->
    <button
      class="submit-button"
      :disabled="selectedMovies.length < 3"
      @click="submitRecommendation"
    >
      All set !
    </button>

    <!-- 검색 결과 모달 -->
    <div class="modal-overlay" v-if="isModalOpen" @click.self="isModalOpen = false">
      <div class="modal-box">
        <h3 class="modal-title">영화를 선택하세요</h3>
        <div class="modal-scroll">
          <div
            class="modal-movie"
            v-for="movie in searchResults"
            :key="movie.tmdb_id"
            @dblclick="selectMovie(movie)"
          >
            <img :src="movie.poster_url" />
            <p>{{ movie.title }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- 로딩 오버레이 -->
    <div class="loading-overlay" v-if="isLoading">
      <div class="loading-box">
        <div class="loading-circle"></div>
        <p class="loading-text">Loading...</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from 'axios'
import { useRouter } from 'vue-router'

const router = useRouter()  

const query = ref('')
const searchResults = ref([])
const selectedMovies = ref([])
const isModalOpen = ref(false)
const isLoading = ref(false)

const searchMovies = async () => {
  if (!query.value) return
  try {
    const res = await axios.get(`http://localhost:8000/api/movies/search/?query=${query.value}`)
    searchResults.value = res.data
    isModalOpen.value = true
  } catch (err) {
    console.error('검색 실패:', err)
  }
}

const selectMovie = (movie) => {
  if (selectedMovies.value.length >= 3) return
  if (selectedMovies.value.find(m => m.tmdb_id === movie.tmdb_id)) return
  selectedMovies.value.push(movie)
  isModalOpen.value = false
  query.value = ''
}

const removeMovie = (index) => {
  selectedMovies.value.splice(index, 1)
}

const submitRecommendation = async () => {
  const ids = selectedMovies.value.map(m => m.tmdb_id)
  isLoading.value = true

  try {
    const res = await axios.post('http://localhost:8000/api/movies/recommend/genre/', {
      selected_ids: ids
    })
    console.log('추천 결과:', res.data)
    router.push({
      name: 'recommendResult',
      query: { selected_ids: ids }
    })
  } catch (err) {
    console.error('추천 실패:', err)
  } finally {
    isLoading.value = false
  }
}
</script>

<style scoped>
@import url('https://fonts.googleapis.com/css2?family=Poppins&display=swap');

.recommend-container {
  background-color: #DCDCDC;
  font-family: 'Poppins', sans-serif;
  text-align: center;
  padding: 4rem 2rem;
  min-height: 100vh;
}

.recommend-title {
  color: #8B2A15;
  font-size: 35px;
  margin-bottom: 3rem;
  font-weight: bold;
}

.search-bar {
  display: flex;
  justify-content: center;
  align-items: center;
  margin-bottom: 5rem;
}

.search-bar input {
  width: 400px;
  height: 45px;
  padding: 0 1rem;
  border-radius: 30px;
  border: none;
  font-size: 1rem;
  font-family: 'Poppins';
}

.search-button {
  background: none;
  border: none;
  font-size: 1.2rem;
  margin-left: -2.5rem;
  cursor: pointer;
}

.selected-movies {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin-bottom: 3rem;
}

.movie-card {
  position: relative;
  width: 300px;
  height: 450px;
  background-color: white;
  border-radius: 12px;
  box-shadow: 3px 3px 8px rgba(0, 0, 0.2, 0.2);
  overflow: hidden;
  display: flex;
  justify-content: center;
  align-items: center;
}

.movie-card img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 12px;
  box-shadow: 3px 3px 8px rgba(0, 0, 1, 1);
}

.empty-placeholder {
  font-size: 2rem;
  color: #8B2A15;
}

.remove-btn {
  position: absolute;
  top: 6px;
  right: 6px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  font-size: 16px;
  font-weight: bold;
  cursor: pointer;
  line-height: 1;
  z-index: 10;
}

.remove-btn:hover {
  background: rgba(0, 0, 0, 0.8);
}

.submit-button {
  background-color: #8B2A15;
  color: white;
  font-size: 1.1rem;
  font-weight: bold;
  padding: 0.8rem 3rem;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.3s ease;
}

.submit-button:disabled {
  background-color: #aaa;
  cursor: not-allowed;
}

/* 모달 스타일 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(50, 50, 50, 0.7);
  backdrop-filter: blur(2px);
  z-index: 1000;
  display: flex;
  justify-content: center;
  align-items: center;
}

.modal-box {
  width: 600px;
  max-height: 80%;
  background-color: #fff;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.modal-title {
  font-size: 1.3rem;
  font-weight: bold;
  margin-bottom: 1rem;
  color: #8B2A15;
}

.modal-scroll {
  overflow-y: auto;
  flex-grow: 1;
  display: flex;
  flex-wrap: wrap;
  gap: 1.2rem;
  justify-content: center;
}

.modal-movie {
  width: 120px;
  cursor: pointer;
  text-align: center;
}

.modal-movie img {
  width: 100%;
  border-radius: 10px;
  transition: 0.2s;
}

.modal-movie img:hover {
  transform: scale(1.05);
}

/* 로딩 오버레이 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(50, 50, 50, 0.6);
  backdrop-filter: blur(1px);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 2000;
}

.loading-box {
  display: flex;
  align-items: center;
  gap: 1rem;
  background: white;
  padding: 1rem 2rem;
  border-radius: 30px;
  box-shadow: 0 0 15px rgba(0, 0, 0, 0.4);
}

.loading-text {
  font-weight: bold;
  color: black;
  font-size: 1.1rem;
}

.loading-circle {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background-color: black;
  animation: blink 1s infinite ease-in-out;
}

@keyframes blink {
  0%, 100% {
    opacity: 0.2;
  }
  50% {
    opacity: 1;
  }
}
</style>
