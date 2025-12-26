<template>
  <div class="floating-container">
    <div class="heading">
      <h1>{{ headingMessage }}</h1>
      <p>이런 영화 어때요?</p>
    </div>

    <div
      v-for="(movie, index) in movies"
      :key="movie.tmdb_id"
      class="poster"
      :style="{
        left: movie.left,
        top: movie.top,
        width: movie.width,
        animationDelay: movie.delay,
      }"
      @click="goToDetail(movie.tmdb_id)"
    >
      <img :src="movie.poster_url" :alt="movie.title" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'

const router = useRouter()
const movies = ref([])
const weather = ref(null)
let resizeTimeout = null  // ✅ debounce용

const headingMessage = computed(() => {
  switch (weather.value) {
    case 'Clear': return '피크닉 가기 좋은 오늘,'
    case 'Rain': return ' 빗소리 들으며 감성 충전,'
    case 'Clouds': return ' 집콕하며 힐링하기 딱 좋은 날,'
    case 'Snow': return '따뜻한 담요와 영화 한 편,'
    case 'Thunderstorm': return  '번개 치는 밤, 몰입감 있는 영화 추천!'
    case 'Drizzle': return ' 촉촉한 하루,'
    case 'Mist': return ' 잔잔하고 깊은 영화가 끌리는 날이에요'
    case 'Fog': return ' 잔잔하고 깊은 영화가 끌리는 날이에요'
    case 'Dust': return '미세먼지 가득한 날,'
    default: return '지친 하루를 끝낸 당신을 위해,'
  }
})

const weatherGenreMap = {
  Clear: [10749, 35, 10402],
  Rain: [18, 10751, 99],
  Clouds: [9648, 14, 80],
  Snow: [16, 12, 10751],
  Thunderstorm: [28, 53, 878],
  Drizzle: [10751, 18],
  Mist: [9648, 878],
  Fog: [9648, 80],
  Haze: [14, 36],
  Dust: [37, 10752],
  Smoke: [80, 53],
  Sand: [12, 28],
  Ash: [36, 99],
  Squall: [28, 53],
  Tornado: [28, 53],
}

const getRandom = (min, max) => Math.random() * (max - min) + min

const goToDetail = (id) => {
  router.push(`/movie/${id}`)
}

const placeMovies = (movieList) => {
  const screenWidth = window.innerWidth
  const screenHeight = window.innerHeight
  const placed = []

  // heading 영역 피하기
  placed.push({ left: 60, top: 50, width: 420, height: 130 })

  const maxAttempts = 200
  const padding = 30
  const finalMovies = []

  for (const movie of movieList) {
    const width = getRandom(170, 300)
    const height = width * 1.5

    let left = 0
    let top = 0
    let isOverlap = true
    let attempt = 0

    while (isOverlap && attempt < maxAttempts) {
      left = getRandom(0, screenWidth - width)
      top = getRandom(200, screenHeight - height)

      isOverlap = placed.some(pos => {
        return !(
          left + width + padding < pos.left ||
          left > pos.left + pos.width + padding ||
          top + height + padding < pos.top ||
          top > pos.top + pos.height + padding
        )
      })

      attempt++
    }

    // ✅ 너무 많이 겹쳐서 못 배치되면 제외
    if (attempt >= maxAttempts ) continue

    placed.push({ left, top, width, height })

    finalMovies.push({
      ...movie,
      width: `${width}px`,
      left: `${left}px`,
      top: `${top}px`,
      delay: `${getRandom(0, 2)}s`,
    })
  }

  return finalMovies
}

const fetchWeatherAndMovies = async () => {
  const API_KEY = import.meta.env.VITE_WEATHER_API_KEY
  const city = 'Seoul'
  const weatherRes = await fetch(
    `https://api.openweathermap.org/data/2.5/weather?q=${city}&appid=${API_KEY}&units=metric`
  )
  const weatherData = await weatherRes.json()
  weather.value = weatherData.weather[0].main

  const genreIds = weatherGenreMap[weather.value] || []
  const query = genreIds.map((id) => `genres=${id}`).join('&')
  const res = await fetch(`/api/movies/recommend/weather/?${query}`)
  const result = await res.json()

  const shuffled = result.sort(() => Math.random() - 0.5)
  const limited = shuffled.slice(0, 30)  // 넉넉히 받아두고

  movies.value = placeMovies(limited)
}

const handleResize = () => {
  clearTimeout(resizeTimeout)
  resizeTimeout = setTimeout(() => {
    fetchWeatherAndMovies()
  }, 500)
}

onMounted(() => {
  fetchWeatherAndMovies()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
})
</script>


<style scoped>
.floating-container {
  position: relative;
  width: 100%;
  height: 100vh;
  background-color: #DCDCDC;
  overflow: hidden;
}

.poster {
  position: absolute;
  animation: float 5s ease-in-out infinite;
  transition: transform 0.3s ease;
  cursor: pointer;
}

.poster:hover {
  transform: scale(1.07) rotate(1deg);
}

.poster img {
  width: 100%;
  height: auto;
  border-radius: 12px;
  box-shadow: 0 4px 10px rgba(0, 1, 0, 1);
}

/* 부드럽게 둥둥 움직이는 애니메이션 */
@keyframes float {
  0%   { transform: translateY(0); }
  50%  { transform: translateY(-10px); }
  100% { transform: translateY(0); }
}

.heading {
  position: absolute;
  top: 50px;
  left: 60px;
  z-index: 100;
  font-family: "Poppins", sans-serif;
  pointer-events: none; /* 마우스 이벤트 무시 */
}

.heading h1 {
  font-family: "Poppins", sans-serif;
  font-size: 50px;
  font-weight: 700;
  margin: 0;
  opacity: 0;
  animation: fadeIn 1.5s ease forwards;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}


.heading p {
  font-family: "Poppins", sans-serif;
  font-size: 35px;
  font-weight: 550;
  margin-top: 8px;
  padding-bottom: 4px;
  border-bottom: 1px solid #ccc;
  display: inline-block;
}

</style>
