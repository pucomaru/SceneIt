<template>
  <div class="home-wrapper">
    <nav class="nav-bar">
      <PixelButton @click="goCommunity">커뮤니티</PixelButton>

      <template v-if="!isLogin">
        <PixelButton @click="goSignup">회원가입</PixelButton>
        <PixelButton @click="goLogin">로그인</PixelButton>
      </template>

      <!-- 로그인 했을 때 -->
      <template v-else>
        <PixelButton @click="goMyPage">마이페이지</PixelButton>
        <PixelButton @click="logout">로그아웃</PixelButton>
      </template>
    </nav>

    <AppHeader />

    <section class="welcome">
      <h1 class="title">WELCOME TO PIXEL CINEMA</h1>
      <p class="subtitle">오늘의 추천 영화를 만나보세요!</p>
      <PixelButton @click="goToRecommend">🎬 START</PixelButton>
    </section>

    <section class="genre-map">
      <!-- <h2>🎮 장르 맵</h2> -->
      <div class="genre-grid">
        <PixelCard
          v-for="genre in genres"
          :key="genre.id"
          :title="genre.name"
          :icon="genre.icon"
          @click="goToGenre(genre.id)"
        />
      </div>
    </section>

    <div class="ground-wrapper">
        <div class="ground"></div>
        <img class="tree tree-left" src="@/assets/images/tree.png" />
        <img class="tree tree-right" src="@/assets/images/tree.png" />

        <!-- 왼쪽 블록 2개 -->
        <div class="block-group block-left">
            <img v-for="(block, index) in leftBlocks" :key="index" class="block" :src="block.src" @click="goTo(block.route)" />
        </div>
        <!-- 오른쪽 블록 2개 -->
        <div class="block-group block-right">
            <img v-for="(block, index) in rightBlocks" :key="index" class="block" :src="block.src" @click="goTo(block.route)" />
        </div>

        <img class="coin coin-left" src="/src/assets/images/coin.png" alt="coin" />
        <img class="coin coin-right" src="/src/assets/images/coin.png" alt="coin" />
        
    </div>

    <!-- ❤️ 좋아요 하트 -->
    <img class="heart-icon" src="/src/assets/images/heart.png" alt="찜 목록" @click="goToLikeList" />

    <AppFooter />
  </div>
</template>


<script setup>

import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user' // ✅ Pinia 스토어 import

import AppHeader from '@/components/layout/AppHeader.vue'
import AppFooter from '@/components/layout/AppFooter.vue'
import PixelButton from '@/components/common/PixelButton.vue'
import PixelCard from '@/components/common/PixelCard.vue'

const router = useRouter()
const userStore = useUserStore() // ✅ Pinia 스토어 사용
const isLogin = computed(() => userStore.isLogin) // ✅ 로그인 여부

const goSignup = () => router.push('/signup')
const goLogin = () => router.push('/login')
const goMyPage = () => router.push('/mypage')
const goCommunity = () => router.push('/community')

const logout = () => {
  userStore.logout() // ✅ Pinia logout 메서드 사용
  alert('로그아웃 되었습니다!')
  router.push('/')
}

const genres = [
  { id: 28, name: '액션', icon: '⚔️' },
  { id: 35, name: '코미디', icon: '😂' },
  { id: 27, name: '공포', icon: '👻' },
  { id: 10749, name: '로맨스', icon: '💕' },
  { id: 16, name: '애니메이션', icon: '🎨' },
  { id: 878, name: 'SF', icon: '🚀' },
]

const leftBlocks = [
  { src: '/src/assets/images/block.png', alt: '액션', route: '/genre-map?genre=28' },
  { src: '/src/assets/images/block.png', route: '/genre-map?genre=35' },
]

const rightBlocks = [
  { src: '/src/assets/images/block.png', route: '/genre-map?genre=16' },
  { src: '/src/assets/images/block.png', route: '/genre-map?genre=10749' },
]

const goTo = (path) => router.push(path)
const goToRecommend = () => router.push({ name: 'recommend' })
const goToGenre = (genreId) => router.push({ name: 'genreMap', query: { genre: genreId } })
const goToLikeList = () => router.push('/like-list') // 경로 조정 가능

</script>

<style scoped>
.home-wrapper {
  padding-top: 56px;
  background-image: url('@/assets/images/pixel-background.png');
  background-size: cover;
  background-position: center center;
  background-repeat: no-repeat;
  min-height: 100vh;

  font-family: 'Press Start 2P', cursive;
  display: flex;
  flex-direction: column;
  align-items: center;
  color: #fff;
}

.title {
  font-size: 36px;
  color: #ffeb3b;
  text-shadow: 3px 3px #000;
  margin-bottom: 20px;
}

.subtitle {
  font-size: 25px;
  color: #ddd;
  text-shadow: 1px 1px #111;
  margin-bottom: 30px;
}

.genre-grid {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 20px;
  margin-top: 20px;
}

section {
  margin-top: 60px;
}

.welcome {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  flex: 1;
  min-height: 60vh;
  padding: 40px 20px;
}

/* 땅 */
.ground-wrapper {
  position: relative;
  width: 100%;
  height: 100px;
  overflow: visible;
  z-index: 10;
}

.ground {
  position: absolute;
  bottom: 0;
  width: 100%;
  height: 100px;
  background-image: url('/src/assets/images/ground.png');
  background-repeat: repeat-x;
  background-size: auto 100px; /* ✅ 원래 비율 유지하면서 y축만 꽉 채움 */
  image-rendering: pixelated;  /* ✅ 픽셀 뭉개짐 방지 */
}

.tree {
  position: absolute;
  bottom: 95px; /* 💡 ground 위에 살짝 떠 있게 */
  width: 150px;
  height: auto;
  z-index: 2;
}

.tree-left {
  left: 50px;
}

.tree-right {
  right: 50px;
  transform: scaleX(-1); /* 뒤집기 */
}

/* 블록 */
.block-group {
  position: absolute;
  bottom: 230px; /* 땅 위에서 점프하면 닿는 위치 */
  display: flex;
  gap: 36px;
  z-index: 5;
}

.block {
  width: 80px;
  height: auto;
  cursor: pointer;
  transition: transform 0.2s ease, filter 0.2s ease;
}

.block:hover {
  transform: scale(1.1);
  filter: brightness(1.3) drop-shadow(2px 2px 0 #000);
}

.block-left {
  left: 150px;
}

.block-right {
  right: 150px;
}

/* 코인 */
@keyframes rotateY {
  0% {
    transform: rotateY(0deg);
  }
  100% {
    transform: rotateY(360deg);
  }
}

.coin {
  position: absolute;
  width: 48px;
  height: auto;
  animation: rotateY 1.5s linear infinite;
  z-index: 6;
  animation: rotateY 1.5s linear infinite;
  transition: transform 0.3s ease;
  transform-style: preserve-3d;
  will-change: transform;
}

/* 블록 위로 띄우기 */
.coin-left {
  left: 165px;   /* block-left 기준 맞춰 조정 */
  bottom: 330px; /* block-bottom 180px + 여유 */
}

.coin-right {
  right: 165px;
  bottom: 330px;
}

/* 찜,좋아요 */
.heart-icon {
  padding-top: 80px;
  position: absolute;
  top: 40px;
  right: 40px;
  width: 160px;
  height: auto;
  cursor: pointer;
  z-index: 999;
  transition: transform 0.2s ease, filter 0.2s ease;
}

.heart-icon:hover {
  transform: scale(1.1);
  filter: brightness(1.3) drop-shadow(0 0 4px red);
}

/* 네비 바 */
.nav-bar {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  padding: 12px;
  background-color: black;
  display: flex;
  justify-content: flex-end;
  gap: 16px;
  z-index: 1000;
}
</style>
