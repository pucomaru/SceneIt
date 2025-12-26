<template>
  <nav class="nav-bar">
    <div class="nav-left">
      <RouterLink to="/" class="nav-item">Home</RouterLink>
    </div>

    <div class="nav-right">
      <RouterLink to="/movies" class="nav-item">Movie</RouterLink>

      <!-- Recommend 메뉴 + 드롭다운 -->
      <div class="nav-item dropdown">
        <span>Recommend</span>
        <div class="dropdown-content">
          <RouterLink to="/recommend/weather" class="dropdown-item">Weather</RouterLink>
          <RouterLink to="/recommend/genre" class="dropdown-item">For you</RouterLink>
        </div>
      </div>


      <template v-if="isLogin">
        <RouterLink to="/community" class="nav-item">Community</RouterLink>
        <RouterLink to="/ai" class="nav-item">Play</RouterLink>
        <RouterLink to="/mypage" class="nav-item">MyPage</RouterLink>
        <span class="nav-item" @click="logout">Logout</span>
      </template>
      <template v-else>
        <RouterLink to="/login" class="nav-item">Login</RouterLink>
        <RouterLink to="/signup" class="nav-item">Signup</RouterLink>
      </template>
    </div>
  </nav>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useUserStore } from '@/stores/user'
import { useRouter } from 'vue-router'

const userStore = useUserStore()
const isLogin = computed(() => userStore.isLogin)
const router = useRouter()

const logout = () => {
  userStore.logout()
  router.push('/')
}

const showDropdown = ref(false)
</script>

<style scoped>
.nav-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 40px;
  font-family: "Poppins", sans-serif;
  background: #DCDCDC;
}

.nav-item {
  margin-left: 15px;
  font-size: 14px;
  text-decoration: none;
  color: #881c0e;
  font-weight: 500;
  cursor: pointer;
  position: relative;
  transition: color 0.3s ease;
}

.nav-item:hover {
  color: #5a0e00;
  text-decoration: underline;
}

.nav-left,
.nav-right {
  display: flex;
  align-items: center;
}

.dropdown {
  position: relative;
}

.dropdown > span {
  display: inline-block;
  padding: 10px 0;
  position: relative;
}

.dropdown-content {
  position: absolute;
  top: 100%;
  left: 50%;
  transform: translateX(-50%);
  z-index: 10;

  display: flex;
  flex-direction: column;

  opacity: 0;
  pointer-events: none;
  transition: opacity 0.3s ease;
}

.dropdown-item {
  padding: 4px 0;
  font-size: 15px;
  color: #333;
  text-decoration: none;
  transform: translateY(-8px);
  opacity: 0;
  transition: transform 0.3s ease, opacity 0.3s ease;
}

/* Hover 시 동작 */
.dropdown:hover .dropdown-content {
  opacity: 1;
  pointer-events: auto;
}

.dropdown:hover .dropdown-item {
  transform: translateY(0);
  opacity: 1;
}

/* 선택 시 강조 효과 */
.dropdown-item:hover {
  color: #000;
  text-decoration: underline;
}


</style>
