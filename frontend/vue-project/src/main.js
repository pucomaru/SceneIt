

import { createApp } from 'vue'
import { createPinia } from 'pinia'
import GoogleLogin from 'vue3-google-login'

import App from './App.vue'
import router from './router'

import axios from 'axios'

const token = localStorage.getItem('access_token')

if (token) {
  axios.defaults.headers.common['Authorization'] = `Bearer ${token}`
}
// import { GoogleLoginPlugin } from 'vue3-google-login'
// import './assets/styles/global.css'

if (window.Kakao && !window.Kakao.isInitialized()) {
  window.Kakao.init('92ca1e9b852c58a68fab7f237e21e1d0')  // REST API 키 ❌, JavaScript 키 ✅
  console.log('✅ Kakao SDK initialized:', window.Kakao.isInitialized())
}

const app = createApp(App)

app.use(GoogleLogin, {
  clientId: '693936678603-0e5hia6cl7nh08l9pg305rn0jcd5g81u.apps.googleusercontent.com',  // Google Cloud Console에서 발급한 ID
  scope: 'profile email openid',
  access_type: 'offline',
  prompt: 'select_account',
})

app.use(createPinia())
app.use(router)

app.mount('#app')
