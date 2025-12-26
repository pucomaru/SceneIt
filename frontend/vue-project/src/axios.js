// src/axios.js
import axios from 'axios'

const instance = axios.create({
  baseURL: '/',  // 그대로 유지해도 됨
})

instance.interceptors.request.use(config => {
  const token = localStorage.getItem('access_token')

  // ✅ 특정 URL에는 Authorization 헤더를 붙이지 않음
  const noAuthRequired = [
    '/api/movies/genres/',
    '/api/accounts/google/signup/',
    '/api/accounts/google/login/',
    // 필요시 더 추가 가능
  ]

  if (token && !noAuthRequired.some(url => config.url.startsWith(url))) {
    config.headers.Authorization = `Bearer ${token}`
  }

  return config
})

export default instance
