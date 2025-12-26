<template>
  <div class="result-container">
    <h2 class="result-title">You might like...</h2>
    <div class="result-wrapper">
      <router-link
        class="result-card"
        v-for="movie in recommendedMovies"
        :key="movie.tmdb_id"
        :to="{ name: 'movieDetail', params: { id: movie.tmdb_id } }"
      >
        <img :src="movie.poster_url" :alt="movie.title" />
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from 'axios'

const route = useRoute()
const recommendedMovies = ref([])

onMounted(async () => {
  try {
    const ids = route.query.selected_ids
    const res = await axios.post('http://localhost:8000/api/movies/recommend/genre/', {
      selected_ids: ids.map(Number)
    })
    recommendedMovies.value = res.data
  } catch (err) {
    console.error('추천 결과 불러오기 실패:', err)
  }
})
</script>

<style scoped>
.result-container {
  background-color: #DCDCDC;
  font-family: 'Poppins', sans-serif;
  text-align: center;
  padding: 4rem 2rem;
  min-height: 100vh;
}

.result-title {
  color: #8B2A15;
  font-size: 2.5rem;
  margin-bottom: 2.5rem;
  font-weight: bold;
}

.result-wrapper {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 2.2rem;
}

.result-card {
  width: 200px;
  height: 290px;
  border-radius: 20px;
  box-shadow: 5px 5px 15px rgba(0, 0, 0, 0.25);
  overflow: hidden;
  background: white;
  transition: transform 0.25s ease-in-out;
  text-decoration: none;
}

.result-card img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  border-radius: 20px;
}

.result-card:hover {
  transform: scale(1.035);
  box-shadow: 8px 8px 20px rgba(0, 0, 0, 0.3);
}
</style>
