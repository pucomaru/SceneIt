import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useUserStore = defineStore('user', () => {
  const isLogin = ref(!!localStorage.getItem('access_token'))

  const login = (access, refresh, username, userId) => {
    console.log('🔥 access:', access)
    if (!access || !refresh || access === 'undefined' || refresh === 'undefined') {
      console.warn('❗ 유효하지 않은 토큰:', access, refresh, username)
      return
    }
    localStorage.setItem('access_token', access)
    localStorage.setItem('refresh_token', refresh)
    localStorage.setItem('username', username)
    localStorage.setItem('user_id', userId) // ✅ 이제 에러 안 남

    isLogin.value = true
  }

  const logout = () => {
    localStorage.removeItem('access_token')
    localStorage.removeItem('refresh_token')
    localStorage.removeItem('username')
    localStorage.removeItem('user_id')
    isLogin.value = false
  }

  return { isLogin, login, logout }
})

