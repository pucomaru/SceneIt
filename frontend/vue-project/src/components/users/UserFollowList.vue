<template>
    <div class="follow-list">
      <h2>{{ title }}</h2>
      <ul>
        <li v-for="u in users" :key="u.id">
          {{ u.username }} ({{ u.email }})
        </li>
      </ul>
    </div>
  </template>
  
  <script setup>
  import { onMounted, ref } from 'vue'
  import { useRoute } from 'vue-router'
  import axios from '@/axios'
  
  const route = useRoute()
  const users = ref([])
  const title = ref('')
  
  onMounted(async () => {
    const type = route.query.type
    title.value = type === 'followers' ? '📥 나를 팔로우한 사람들' : '📤 내가 팔로우한 사람들'
  
    const token = localStorage.getItem('access_token')
    const res = await axios.get(`/api/accounts/mypage/follows/?type=${type}`, {
      headers: { Authorization: `Bearer ${token}` }
    })
    users.value = res.data
  })
  </script>
  
  <style scoped>
  .follow-list {
    padding: 30px;
  }
  </style>
  