<template>
  <div>
    <!-- 첫 화면 섹션 -->
    <section class="first-section" ref="firstSection">
      <h1 class="logo-text" ref="logo">SceneIt</h1>
    </section>

    <!-- 역대 영화 애니메이션 효과 섹션 -->
    <section class="second-section">
      <MovieGallery />
    </section>

    <!-- 메뉴 -->
    <section class="third-section">
      <nav class="menu">
        <router-link to="/movies">Movie</router-link>
        <template v-if="isLogin">
          <router-link to="/community">Community</router-link>
          <router-link to="/recommend/weather">Recommend</router-link>
          <router-link to="/ai">Play</router-link>
          <router-link to="/mypage">MyPage</router-link>
          <a @click.prevent="logout">Logout</a>
        </template>
        <template v-else>
          <router-link to="/signup">Signup</router-link>
          <router-link to="/login">Login</router-link>
          <router-link to="/community">Community</router-link>
          <router-link to="/recommend/weather">Recommend</router-link>
        </template>
      </nav>
    </section>
  </div>
</template>

<script setup>
import MovieGallery from '@/views/MovieGallery.vue'
import { computed, onMounted, ref } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'
import gsap from 'gsap'
import { ScrollTrigger } from 'gsap/ScrollTrigger'

gsap.registerPlugin(ScrollTrigger)

const userStore = useUserStore()
const isLogin = computed(() => userStore.isLogin)
const router = useRouter()

const logout = () => {
  userStore.logout()
  router.push('/')
}

// 애니메이션용 ref
const logo = ref(null)
const firstSection = ref(null)

onMounted(() => {
  gsap.to(logo.value, {
    scrollTrigger: {
      trigger: firstSection.value,
      start: 'top top',
      end: 'bottom top',
      scrub: true,
    },
    top: '50%',           // 수직 중앙
    left: '50%',          // 수평 중앙
    xPercent: -50,        // 자기 너비의 50% 왼쪽으로
    yPercent: -50,        // 자기 높이의 50% 위쪽으로
    opacity: 0,
    scale: 2,
    ease: 'none',
  })
})
</script>

<style scoped>
@font-face {
  font-family: 'YWFT';
  src: url('@/assets/fonts/YWFT.otf') format('opentype');
}

.first-section {
  height: 100vh;
  background-color: #8B2A15;
  display: flex;
  align-items: flex-end;
  justify-content: flex-start;
  padding: 4rem;
  position: relative;
  overflow: hidden;
}

.logo-text {
  color: #DCDCDC;
  font-style: italic;
  font-family: 'YWFT', serif;
  font-size: 10vw;
  line-height: 1.1;
  margin: 0;
  bottom: 10rem;
  position: absolute;
  top: auto;
  left: 4rem;
  transform: translate(0, 0);
  will-change: transform, opacity;
  /* 초기 위치: 왼쪽 하단 */
}

.second-section {
  min-height: 100vh;
  padding: 0;
  margin: 0;
  background-color: #8B2A15;
}

.third-section {
  background-color: #8B2A15;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
}

.menu {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 2rem;
}

.menu a,
.menu router-link {
  color: #DCDCDC;
  text-decoration: none;
  font-family: 'YWFT', serif;
  font-size: 1.5rem;
  letter-spacing: 0.05em;
  transition: all 0.3s ease;
  position: relative;
}

.menu a::after,
.menu router-link::after {
  content: '';
  position: absolute;
  width: 0%;
  height: 2px;
  background: #DCDCDC;
  bottom: -8px;
  left: 0;
  transition: width 0.4s ease;
}

.menu a:hover::after,
.menu router-link:hover::after {
  width: 100%;
}

.menu a:hover,
.menu router-link:hover {
  opacity: 0.8;
  transform: translateY(-3px);
}
</style>
