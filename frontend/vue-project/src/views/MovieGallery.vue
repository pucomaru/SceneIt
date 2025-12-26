<template>
  <section class="work-grid">
    <div
      v-for="(movie, index) in movies"
      :key="index"
      class="grid-item"
      :id="`poster-${index}`"
    >
      <img :src="movie.poster_url" alt="poster" />
    </div>
  </section>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import axios from 'axios'
import Lenis from 'lenis'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/all'

const movies = ref([])

const fetchMovies = async () => {
  try {
    const response = await axios.get('http://localhost:8000/api/movies/limited', {
      headers: {
        Authorization: '',
      },
    })
    movies.value = response.data
  } catch (err) {
    console.error('Error fetching movies:', err)
  }
}

const setupScrollAnimations = () => {
  gsap.registerPlugin(ScrollTrigger)
  const lenis = new Lenis()

  lenis.on('scroll', ScrollTrigger.update)
  gsap.ticker.add((time) => {
    lenis.raf(time * 1000)
  })
  gsap.ticker.lagSmoothing(0)

  const posters = document.querySelectorAll('.grid-item')

  posters.forEach((poster, index) => {
    const randomOffset = Math.random() * 100 // 각 포스터 시작지점 랜덤
    const baseScale = 1

    gsap.set(poster, {
      scale: baseScale,
      opacity: 0.6,
      zIndex: 1,
    })

    ScrollTrigger.create({
      trigger: poster,
      start: `top+=${randomOffset} center`,
      end: `bottom center`,
      scrub: true,
      onUpdate: (self) => {
        const progress = self.progress

        if (progress > 0.4 && progress < 0.6) {
          gsap.to(poster, {
            scale: 1.1,
            opacity: 1,
            zIndex: 10,
            ease: 'power3.out',
            duration: 0.2,
          })
        } else {
          gsap.to(poster, {
            scale: baseScale,
            opacity: 0.3,
            zIndex: 1,
            ease: 'power3.inOut',
            duration: 0.2,
          })
        }
      },
    })
  })

  ScrollTrigger.refresh()
}
onMounted(async () => {
  await fetchMovies()
  await nextTick()
  setupScrollAnimations()
})
</script>

<style scoped>
.work-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 0;
  padding: 0;
  background-color: #8C2A15;
}

.grid-item {
  padding: 0;
  margin: 0;
  width: 100%;
  aspect-ratio: 2 / 3;
  overflow: hidden;
  will-change: transform;
  transform-origin: center center;
  transition: transform 0.3s ease, opacity 0.3s ease;
}

.grid-item img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  display: block;
}
</style>
