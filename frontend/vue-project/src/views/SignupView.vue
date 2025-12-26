<template>
  <div class="signup-page">
    <div class="signup-container">
      <h1>Sign Up</h1>
      <p class="sub-title">Welcome!</p>
      <form @submit.prevent="goNext">
        <input v-model="username" placeholder="Enter Your Username" required />
        <p v-if="username.length > 0 && username.length < 5" class="error">❗ 아이디는 5자 이상이어야 합니다.</p>

        <input v-model="email" type="email" placeholder="Enter Your Email" required />
        
        <input v-model="password" type="password" placeholder="Enter Your Password" required />
        <p v-if="password.length > 0 && password.length < 8" class="error">❗ 비밀번호는 8자 이상이어야 합니다.</p>

        <input v-model="confirmPassword" type="password" placeholder="Please enter your password again" required />
        <p v-if="password !== confirmPassword && confirmPassword" class="error">❗ 비밀번호가 일치하지 않습니다.</p>


        <button type="submit" class="submit-button">Sign Up</button>
      </form>

      <div class="login-line">
        Already have an account? <span @click="router.push('/login')">Login</span>
      </div>

      <div class="divider">or</div>

      <div class="google-login" @click="googleSignup">
        <img src="https://www.svgrepo.com/show/475656/google-color.svg" alt="Google" width="18" />
        Sign up with Google
      </div>

      <div class="kakao-login" @click="kakaoSignup">
        <img src="@/assets/images/kakaoicon.png" alt="Kakao" width="18" />
        Sign up with Kakao
      </div>
    </div>
  </div>
</template>


<script setup>
import { ref } from 'vue'
import axios from '@/axios'
import { useRouter } from 'vue-router'
import { onMounted } from 'vue'
import { googleTokenLogin } from 'vue3-google-login'
import { useUserStore } from '@/stores/user'

const userStore = useUserStore()
const router = useRouter()

const username = ref('')
const password = ref('')
const confirmPassword = ref('')
const email = ref('')
const gender = ref('')
const birth_date = ref('')
const genreOptions = ref([
  { id: 28, name: '액션' },
  { id: 12, name: '모험' },
  { id: 16, name: '애니메이션' },
  { id: 35, name: '코미디' },
  { id: 80, name: '범죄' },
  { id: 99, name: '다큐멘터리' },
  { id: 18, name: '드라마' },
  { id: 10751, name: '가족' },
  { id: 14, name: '판타지' },
  { id: 36, name: '역사' },
  { id: 27, name: '공포' },
  { id: 10402, name: '음악' },
  { id: 9648, name: '미스터리' },
  { id: 10749, name: '로맨스' },
  { id: 878, name: 'SF' },
  { id: 10770, name: 'TV 영화' },
  { id: 53, name: '스릴러' },
  { id: 10752, name: '전쟁' },
])
const selectedGenres = ref([])

onMounted(async () => {
  try {
    const res = await axios.get('/api/movies/genres/', {
      headers: {
        Authorization: undefined  // ✅ 자동 토큰 제거
      }
    })
    console.log('🔥 장르 목록:', res.data)
    genreOptions.value = res.data
  } catch (err) {
    console.error('❌ 장르 API 호출 실패:', err)
  }
})


const goNext = async () => {
  if (password.value !== confirmPassword.value) {
    alert('비밀번호가 일치하지 않습니다!')
    return
  }
  if (username.value.length < 5 || password.value.length < 8) {
    alert('아이디 또는 비밀번호가 너무 짧습니다.')
    return
  }

  try {
    // 이메일 중복 여부 확인용 임시 API 요청
    const res = await axios.post('/api/accounts/check-email/', {
      email: email.value
    })

    if (res.data.exists) {
      alert('이미 가입된 이메일입니다. 로그인 해주세요.')
      router.push('/login')
      return
    }

    router.push({
      name: 'plus-signup',
      query: {
        username: username.value,
        email: email.value,
        password: password.value
      }
    })
  } catch (err) {
    console.error(err)
    alert('이메일 중복 확인 중 오류가 발생했습니다.')
  }
}


const googleSignup = async () => {
  try {
    const response = await googleTokenLogin()
    const accessToken = response.access_token

    // ✅ access_token 보내서 이미 가입된 유저인지 확인
    const res = await axios.post('/api/accounts/google/login/', {
      access_token: accessToken,
    })

    if (res.data.already_registered) {
      // 👉 이미 가입된 유저 → 바로 로그인 처리
      alert('이미 가입된 계정입니다! 바로 로그인됩니다.')
      userStore.login(res.data.access_token, res.data.refresh_token)
      router.push('/')
    } else {
      // 👉 새 유저 → 추가 정보 입력 페이지로 이동
      router.push({ name: 'plus-signup', query: { token: res.data.google_access_token } })
    }

  } catch (err) {
    console.error(err)
    alert('소셜 로그인 중 오류가 발생했어요!')
  }
}

const kakaoSignup = () => {
  if (!window.Kakao.isInitialized()) {
    window.Kakao.init('92ca1e9b852c58a68fab7f237e21e1d0')  // 꼭 JS 키!
  }

  window.Kakao.Auth.login({
    scope: 'profile_nickname',
    success: async function (authObj) {
      console.log('✅ 카카오 로그인 성공!', authObj)

      try {
        const res = await axios.post('/api/accounts/kakao/login/', {
          access_token: authObj.access_token,
        })

        if (res.data.already_registered) {
          alert('이미 가입된 카카오 계정입니다! 로그인으로 이동합니다.')
          router.push('/login')
        } else {
          // 추가 정보 입력 페이지로 이동
          router.push({ name: 'kakaoSignup', query: { token: res.data.kakao_access_token } })
        }

      } catch (err) {
        console.error('❌ 카카오 로그인 오류', err)
        alert('카카오 로그인 실패! 서버 확인 필요')
      }
    },
    fail: function (err) {
      console.error('❌ 카카오 로그인 실패:', err)
      alert('카카오 로그인 실패')
    },
  })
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
}

.signup-container {
  width: 100%;
  max-width: 400px;
  text-align: center;
  padding: 20px;
}

h1 {
  font-size: 30px;
  font-weight: 900;
  margin-bottom: 4px;
  color: #222;
}

.sub-title {
  font-size: 22px;
  font-weight: 900;
  color: #8B2A15;
  margin-top: 2px;
  margin-bottom: 24px;
}

input, select {
  width: 75%;
  padding: 12px;
  margin-bottom: 12px;
  border-radius: 8px;
  background-color: f8f8f8;
  border: 1.5px solid #ccc;
  font-family: "Poppins", sans-serif;
  font-size: 400;
  font-size: 12px;
}

input:focus {
  border-color: #8B2A15;
  outline: none;
  box-shadow: 0 0 0 2px rgba(154, 38, 23, 0.1);
}

.submit-button {
  width: 82%;
  padding: 14px;
  background-color: #8B2A15;
  color: white;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 300;
  cursor: pointer;
  transition: 0.2s;
}

.submit-button:hover {
  background-color: #8B2A15;
}

.error {
  font-size: 12px;
  color: crimson;
  margin: 2px 0 10px;
  padding: 0 40px;
  text-align: left;
  max-width: 100%;
  box-sizing: border-box;
  word-break: keep-all;
  display: flex;
  align-items: center;
  gap: 4px;
}

.login-line {
  margin: 16px 0;
  font-size: 14px;
  color: #444;
}
.login-line span {
  color: #8B2A15;
  font-weight: 500;
  cursor: pointer;
}

.divider {
  display: flex;
  align-items: center;
  text-align: center;
  margin: 16px 0;
}

.divider::before,
.divider::after {
  content: '';
  flex: 1;
  height: 2px;
  background-color: #ccc;
}
.divider::before {
  margin-right: .75em;
}
.divider::after {
  margin-left: .75em;
}

.google-login,
.kakao-login {
  width: 77%;
  height: 10px;
  margin: 12px auto; /* ✅ 가운데 정렬 */
  padding: 12px;
  margin-bottom: 10px;
  border: 1.5px solid #ccc;
  border-radius: 8px;
  background-color: #f8f8f8;
  font-size: 14px;
  font-family: "Poppins", sans-serif;
  font-weight: 500;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  cursor: pointer;
  transition: 0.2s;
}

.google-login:hover,
.kakao-login:hover {
  background-color: #f1f1f1;
}
</style>
