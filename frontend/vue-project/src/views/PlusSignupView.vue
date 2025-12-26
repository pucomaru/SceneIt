<template>
  <div class="signup-page">
    <div class="form-wrapper">
      <h1>Tell us about yourself</h1>

      <label class="form-label">Please enter your birthday</label>
      <input v-model="birth_date" type="date" required />

      <label class="form-label">Please select your gender</label>
      <div class="gender-group">
        <button
          type="button"
          :class="{ selected: gender === 'male' }"
          @click="gender = 'male'"
        >Man</button>
        <button
          type="button"
          :class="{ selected: gender === 'female' }"
          @click="gender = 'female'"
        >Woman</button>
      </div>

      <label class="form-label">What kind of genres do you like?</label>
      <div class="genre-group">
        <label
          v-for="genre in genreOptions"
          :key="genre.tmdb_id"
          class="genre-box"
          :class="{ selected: selectedGenres.includes(genre.tmdb_id) }" 
        >
          <input
            type="checkbox"
            :value="genre.tmdb_id"
            v-model="selectedGenres"
          />
          {{ genre.name }}
        </label>

      </div>

      <button class="submit-button" type="submit" @click.prevent="signup">All set !</button>
    </div>
  </div>
  <!-- <pre>{{ genreOptions }}</pre> -->
</template>


<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import axios from '@/axios'
import { useUserStore } from '@/stores/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const accessToken = route.query.token
const gender = ref('')
const birth_date = ref('')
const selectedGenres = ref([])
const genreOptions = ref([])

onMounted(async () => {
  try {
    const res = await axios.get('/api/movies/genres/', {
      headers: {}  // ✅ 인증 헤더 제거
    })
    genreOptions.value = res.data
  } catch (err) {
    console.error('장르 불러오기 실패', err)
  }
})


const signup = async () => {
  try {
    const payload = {
      gender: gender.value,
      birth_date: birth_date.value,
      genres: selectedGenres.value,
    }

    let endpoint = '/api/accounts/signup/' // 기본은 일반 회원가입

    if (route.query.token) {
      // 소셜 회원가입
      endpoint = '/api/accounts/google/signup/'
      payload.access_token = route.query.token
    } else {
      // 일반 회원가입
      payload.username = route.query.username
      payload.email = route.query.email
      payload.password = route.query.password
    }

    const res = await axios.post(endpoint, payload)

    userStore.login(res.data.access_token, res.data.refresh_token)
    router.push('/login')
  } catch (err) {
    console.error(err)
    const msg = err.response?.data?.detail

    if (msg === '이미 가입된 계정입니다.') {
      alert('이미 가입된 계정입니다. 로그인 해주세요.')
      router.push('/login')
    } else {
      alert(route.query.token ? '소셜 회원가입 실패! 다시 시도해주세요.' : '회원가입 실패! 다시 확인해주세요.')
    }
  }
}




</script>

<style>
html, body, #app {
  height: 100%;
  margin: 0;
  padding: 0;
}
</style>

<style scoped>
.signup-page {
  background-color: #DCDCDC;
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding-top: 40px;
}

.form-wrapper {
  max-width: 500px;
  width: 100%;
  text-align: center;
  padding: 24px;
}

h1 {
  font-size: 24px;
  font-weight: 700;
  margin-bottom: 32px;
  color: #111;
}

.form-label {
  display: block;
  font-weight: 600;
  color: #9a2617;
  margin: 16px 0 8px;
  font-size: 15px;
  text-align: center;
}

input[type="date"] {
  width: 80%;
  margin: 0 auto 20px;
  padding: 12px;
  font-size: 14px;
  border: 1.5px solid #ccc;
  border-radius: 8px;
  display: block;
}

.gender-group {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-bottom: 24px;
}

.gender-group button {
  padding: 10px 20px;
  border: 1.5px solid #bbb;
  border-radius: 8px;
  background-color: #fff;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.gender-group button.selected {
  background-color: #9a2617;
  color: white;
  border-color: #9a2617;
}

.genre-group {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
  margin-bottom: 32px;
}

.genre-box {
  background-color: #fff;
  color: #333;
  border: 1.5px solid #999;
  padding: 12px 18px;
  border-radius: 999px;
  font-size: 14px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.genre-box.selected {
  background-color: #9a2617;  /* ✅ 선택 시 배경 진하게 */
  color: #fff;                /* ✅ 글씨 색 반전 */
  border-color: #9a2617;
}


.genre-box input[type="checkbox"] {
  display: none;
}

.submit-button {
  width: 100%;
  padding: 14px;
  font-size: 16px;
  font-weight: bold;
  background-color: #9a2617;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
}

.submit-button:hover {
  background-color: #7c1e12;
}
</style>
