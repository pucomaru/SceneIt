<template>
  <div class="search-page">
    <!-- 네비게이션 바 (추후 Layout.vue에서 추가 예정) -->
    <!-- <NavBar /> -->

    <!-- 검색창 -->
    <div class="search-bar">
      <input
        type="text"
        v-model="searchQuery"
        placeholder="Search"
      />
    </div>

    <!-- 검색 결과 -->
    <div v-if="movies.length">
      <h2 class="result-title">Search Results</h2>
      <div class="result-grid">
        <div
          v-for="movie in movies"
          :key="movie.tmdb_id"
          class="poster"
          @click="goToDetail(movie.tmdb_id)"
        >
          <img :src="movie.poster_url" :alt="movie.title" />
        </div>
      </div>
    </div>

    <!-- 검색 결과 없을 경우 -->
    <div v-else class="no-results">
      <p>
        “<strong>{{ searchQuery }}</strong>” 와 일치하는 검색어가 없습니다
      </p>
      <ul>
        <li><span class="check-icon">✔</span> 철자가 정확한 지 확인해주세요.</li>
        <li><span class="check-icon">✔</span> 다른 키워드를 입력해 보세요.</li>
        <li><span class="check-icon">✔</span> 인기 있는 영화부터 둘러보세요.</li>
        <li><span class="check-icon">✔</span> 다른 유저가 좋아요한 영화를 둘러보세요.</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import debounce from 'lodash/debounce'
import { ref, watch} from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()
const movies = ref([])
const searchQuery = ref(route.query.query || '')

const fetchResults = async (query) => {
  try {
    const res = await fetch(`http://127.0.0.1:8000/api/movies/search/?query=${query}`)
    movies.value = await res.json()
  } catch (err) {
    console.error('검색 결과 불러오기 실패:', err)
  }
}

watch(
  searchQuery,
  debounce(async (newQuery) => {
    const trimmed = newQuery.trim()
    if (trimmed.length >= 2) {
      await fetchResults(trimmed)
    } else {
      movies.value = []
    }
  }, 300)  // 너무 빠르면 순간적으로 '부'만 들어간 상태로 검색됨
)
// 최초 검색 쿼리 불러오기
fetchResults()

const goToDetail = (tmdbId) => {
  router.push({ name: 'movieDetail', params: { id: tmdbId } })
}
</script>

<style scoped>
.search-page {
  background-color: #DCDCDC;
  padding: 40px;
}

.search-bar {
  display: flex;
  justify-content: center;
  margin-bottom: 40px;
}

.search-bar input {
  width: 400px;
  padding: 12px;
  font-size: 1rem;
  border-radius: 10px;
  border: 1.5px solid #ccc;
}

input:focus {
  outline: none;
  border-color: #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}

.result-title {
  font-size: 1.2rem;
  font-weight: bold;
  color: #333;
  margin-left: 40px;
  margin-bottom: 20px;
}

.result-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 20px;
  padding: 0 40px;
}

.poster {
  background-color: #ccc;
  width: 100%;
  aspect-ratio: 2 / 3;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
}

.poster img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.no-results {
  text-align: center;
  font-size: 1rem;
  color: #333;
  line-height: 2;
}

.no-results ul {
  list-style: none;
  padding: 0;
  margin-top: 20px;
  display: inline-block;
  text-align: left;
}

.no-results li {
  margin-bottom: 10px;
  font-weight: 500;
  display: flex;
  align-items: center;
}

.check-icon {
  display: inline-block;
  background-color: #8C2A15;
  color: white;
  font-size: 0.85rem;
  border-radius: 4px;
  padding: 2px 6px;
  margin-right: 8px;
  line-height: 1;
}
</style>