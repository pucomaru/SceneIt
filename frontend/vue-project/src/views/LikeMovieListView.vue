<template>
    <div class="like-movie-list">
      <h2>❤️ 내가 좋아요한 영화</h2>
  
      <div v-if="movies.length === 0">
        <p>아직 좋아요한 영화가 없어요 😢</p>
      </div>
  
      <div class="movie-grid" v-else>
        <div v-for="movie in movies" :key="movie.id" class="movie-card">
          <img :src="movie.poster_url" alt="포스터" />
          <h3>{{ movie.title }}</h3>
          <p class="date">개봉일: {{ movie.release_date }}</p>
          <p class="overview">{{ movie.overview }}</p>
        </div>
      </div>
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue'
  import axios from '@/axios'
  
  const movies = ref([])
  
  onMounted(async () => {
    try {
      const res = await axios.get('/api/movies/liked/', {
        headers: {
          Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        },
      })
      movies.value = res.data
    } catch (err) {
      console.error('좋아요한 영화 불러오기 실패:', err)
    }
  })
  </script>
  
  <style scoped>
  .like-movie-list {
    padding: 40px;
    color: rgb(0, 0, 0);
    font-family: 'Press Start 2P', cursive;
  }
  
  .movie-grid {
    display: flex;
    flex-wrap: wrap;
    gap: 24px;
    margin-top: 20px;
  }
  
  .movie-card {
    background: #111;
    padding: 16px;
    border-radius: 10px;
    width: 200px;
    text-align: center;
    box-shadow: 0 0 8px #000;
    transition: transform 0.2s ease;
  }
  
  .movie-card:hover {
    transform: scale(1.05);
  }
  
  .movie-card img {
    width: 100%;
    border-radius: 6px;
    object-fit: cover;
    margin-bottom: 10px;
  }
  
  .date {
    font-size: 12px;
    color: #ccc;
    margin-bottom: 8px;
  }
  
  .overview {
    font-size: 10px;
    color: #aaa;
  }
  </style>
  