<template>
  <div 
    class="movie-card" 
    @click="goToDetail"
    @mouseover="hover = true" @mouseleave="hover = false">
    <img :src="movie.poster_url" alt="영화 포스터" class="poster" />
    <div v-if="hover" class="overlay">
      <h3>{{ movie.title }}</h3>
      <p>장르: {{ movie.genre_names.join(', ') }}</p>
      <p>개봉일: {{ movie.release_date }}</p>
      <p class="overview">{{ movie.overview }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import {useRouter} from 'vue-router'

const props = defineProps({ movie: Object })
const hover = ref(false)

const router = useRouter() 
const goToDetail = () => {
  router.push({ name: 'movieDetail', params: { id: props.movie.tmdb_id } })  
}
</script>

<style scoped>
.movie-card {
  position: relative;
  width: 200px;
  height: 300px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.3s ease;
}
.movie-card:hover {
  transform: scale(1.05);
}
.poster {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.75);
  color: white;
  padding: 10px;
  font-size: 14px;
  overflow-y: auto;
}
.overview {
  margin-top: 0.5rem;
  font-size: 12px;
  line-height: 1.4;
}
</style>
