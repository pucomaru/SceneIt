<template>
  <div class="login-page">
    <div class="login-container">
      <h1>Login</h1>
      <p class="sub-title">Welcome back!</p>
      <form @submit.prevent="login">
        <input v-model="username" type="text" placeholder="Enter Your Username / Email" required />
        <input v-model="password" type="password" placeholder="Enter Your Password" required />
        <!-- <div class="forgot-password">Forgot Password?</div> -->
        <button type="submit">Login</button>
      </form>

      <div class="signup-line">
        Don't have an account?
        <span @click="router.push('/signup')">Sign up</span>
      </div>

      <div class="divider">or</div>

      <div class="google-login" @click="googleLogin">
        <img src="https://www.svgrepo.com/show/475656/google-color.svg" alt="Google" width="15" />
        Login with Google
      </div>

      <div class="kakao-login"  @click="kakaoLogin">
        <img src="@/assets/images/kakaoicon.png" alt="Kakao" width="20" />
        Login with Kakao
      </div>
    </div>
  </div>
</template>


<script setup>

import { ref } from 'vue'
import axios from '@/axios'
import { useRouter } from 'vue-router'
import { googleTokenLogin } from 'vue3-google-login'
import { useUserStore } from '@/stores/user'  // ✅ 추가

const username = ref('')
const password = ref('')
const router = useRouter()
const userStore = useUserStore() // ✅ 추가

const login = async () => {
  try {
    const res = await axios.post('/api/accounts/login/', {
      username: username.value,
      password: password.value,
    })

    const access = res.data.access
    const refresh = res.data.refresh
    
    
    const userRes = await axios.get('/api/accounts/user/', {
      headers: {
        Authorization: `Bearer ${access}`,
      },
    })
    console.log('✅ userRes.data:', userRes.data)
    localStorage.setItem('user_id', userRes.data.id)
    userStore.login(access, refresh, userRes.data.username) // ✅ Pinia로 상태 변경

    router.push('/') // 또는 window.location.href = '/' 로 테스트

  } catch (err) {
    alert('로그인 실패! 아이디나 비밀번호를 확인해주세요')
    console.error(err)
  }
}

const googleLogin = async () => {
  try {
    const response = await googleTokenLogin()
    const accessToken = response.access_token

    const res = await axios.post('/api/accounts/google/login/', {
      access_token: accessToken,
    })

    if (res.data.already_registered) {
      // ✅ 성공 케이스
      userStore.login(res.data.access_token, res.data.refresh_token, res.data.username, res.data.user_id)
      alert('소셜 로그인 성공!')
      router.push('/')
    } else {
      // ❗ 가입 안 된 경우
      alert('가입되지 않은 구글 계정입니다. 회원가입을 진행해주세요.')
      router.push({ name: 'signup', query: { token: res.data.google_access_token } })
    }

  } catch (err) {
    console.error(err)
    alert('소셜 로그인 중 오류 발생!')
  }
}

const kakaoLogin = () => {
  if (!window.Kakao.isInitialized()) {
    window.Kakao.init('92ca1e9b852c58a68fab7f237e21e1d0')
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
          // ✅ 기존 유저 → 바로 로그인
          userStore.login(res.data.access_token, res.data.refresh_token, res.data.username)
          localStorage.setItem('user_id', res.data.user_id)
          router.push('/')
        } else {
          // ✅ 신규 유저 → 회원가입 페이지로 이동
          router.push({ name: 'kakaoSignup', query: { token: res.data.kakao_access_token } })
        }

      } catch (err) {
        console.error('❌ 백엔드 오류', err)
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
.login-page {
  background-color: #DCDCDC;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  overflow: hidden; /* 💥 스크롤 없애고 정가운데 강제 배치 */
}

.login-container {
  width: 100%;
  max-width: 400px;
  max-height: 90vh; /* 💥 너무 긴 경우 대비 */
  overflow-y: auto; /* 내용 스크롤 허용 (혹시 폼이 더 길어질 경우) */
  text-align: center;
}

.login-container h1 {
  font-size: 30px;
  font-weight: 900;
  color: #222;
  margin-bottom: 4px;
}

.sub-title {
  font-size: 24px;
  font-weight: 900;
  color: #8B2A15;
  margin-top: 2px;
  margin-bottom: 24px;
}

input {
  display: block;
  width: 75%;
  margin: 0 auto 16px;
  padding: 14px;
  border: 1.5px solid #ccc;
  border-radius: 8px;
  color: black;
  background-color: #f8f8f8;
  font-size: 12px;
  font-family: "Poppins", sans-serif;
  font-weight: 400;
  transition: 0.2s;
}

input:focus {
  outline: none;
  border-color: #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}

button[type="submit"] {
  display: block;
  width: 82%;
  margin: 16px auto 0;
  padding: 14px;
  font-size: 14px;
  font-weight: 300;
  background-color: #8B2A15;
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: 0.2s;
}

.google-login,
.kakao-login {
  height: 10px;
  width: 77%; /* ✅ input이랑 맞춤 */
  margin: 12px auto; /* ✅ 가운데 정렬 */
  padding: 14px;
  border: 1px solid #a9a9a9;
  border-radius: 8px;
  background-color: #f8f8f8;
  font-size: 14px;
  font-family: "Poppins", sans-serif;
  font-weight: 600;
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

.forgot-password {
  font-size: 14px;
  color: #8B2A15;
  font-weight: 500;
  margin-bottom: 16px;
  cursor: pointer;
}

.signup-line {
  margin: 24px 0 12px;
  font-size: 14px;
  color: #333;
}

.signup-line span {
  font-weight: 500;
  color: #8B2A15;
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

.divider:not(:empty)::before {
  margin-right: .75em;
}

.divider:not(:empty)::after {
  margin-left: .75em;
}
</style>


