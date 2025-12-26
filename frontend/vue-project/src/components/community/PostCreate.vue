<template>
    <div class="modal-overlay" @click.self="goBack">
      <div class="modal-content">
        <div class="modal-header">
          <button @click="goBack" class="btn-cancel">취소</button>
          <h3>새 게시물 작성</h3>
          <span></span>
        </div>
  
        <form @submit.prevent="submitPost">
          <p class="username">{{ nickname || username }}</p>
  
          <input
            class="title-input"
            v-model="title"
            type="text"
            placeholder="제목을 입력하세요"
            required
          />
  
          <textarea
            class="content-input"
            v-model="content"
            placeholder="내용을 입력하세요"
            rows="6"
            required
          ></textarea>
  
          <input type="file" @change="handleImage" accept="image/*" />
  
          <img v-if="imagePreview" :src="imagePreview" class="image-preview" />
  
          <button type="submit" class="btn-submit">작성하기</button>
        </form>
  
        <p v-if="error" class="error-msg">{{ error }}</p>
      </div>
    </div>
  </template>
  
  <script setup>
  import { ref, onMounted } from 'vue'
  import { useRouter } from 'vue-router'
  import axios from '@/axios'
  import { useUserStore } from '@/stores/user'

  
  const title = ref('')
  const content = ref('')
  const imageFile = ref(null)
  const imagePreview = ref(null)
  const error = ref(null)
  const username = ref('')
  const nickname = ref('') 
  const router = useRouter()
  const userStore = useUserStore()
  const emit = defineEmits(['close', 'created'])

onMounted(async () => {
  // 여러 방법으로 username 가져오기 시도
  let foundUsername = ''
  
  // 1. userStore에서 가져오기 시도
  if (userStore.user && userStore.user.username) {
    foundUsername = userStore.user.username
  }
  // 2. localStorage에서 다양한 키로 시도
  else {
    foundUsername = 
      localStorage.getItem('username') || 
      localStorage.getItem('user_name') || 
      localStorage.getItem('userName') ||
      ''
  }
  
  // 3. 만약 아직도 없다면 API로 현재 사용자 정보 가져오기
  if (!foundUsername) {
    try {
      const token = localStorage.getItem('access_token')
      if (token) {
        const response = await axios.get('/api/accounts/profile/', {
          headers: { Authorization: `Bearer ${token}` }
        })
        foundUsername = response.data.username
        nickname.value = response.data.nickname || ''  // ✅ 닉네임도 여기서 셋팅
      }
    } catch (err) {
      console.error('사용자 정보 가져오기 실패:', err)
    }
  }
  
  username.value = foundUsername || '익명'
  
  // 디버깅용 - 콘솔에서 확인
  console.log('🔍 Username 찾기 결과:', username.value)
  console.log('📦 localStorage 전체:', { ...localStorage })
})

  
  function handleImage(event) {
    const file = event.target.files[0]
    if (file) {
      imageFile.value = file
      imagePreview.value = URL.createObjectURL(file)
    }
  }
  
  async function submitPost() {
    error.value = null
    const token = localStorage.getItem('access_token')
    if (!token) return router.push('/login')
  
    const formData = new FormData()
    formData.append('title', title.value)
    formData.append('content', content.value)
    if (imageFile.value) {
      formData.append('image', imageFile.value)
    }
  
    try {
      await axios.post('/api/community/posts/', formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data',
        },
      })

      emit('created')
      emit('close')
    } catch (e) {
      console.error(e)
      error.value = e.response?.data?.detail || '게시글 작성 실패'
    }
  }
  function goBack() {
    emit('close')  // 라우터 이동 대신 모달 닫기
  }
  </script>
  
  <style scoped>
  .modal-overlay {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.4);
    z-index: 1000;
    display: flex;
    justify-content: center;
    align-items: center;
  }
  
  .modal-content {
    background: white;
    padding: 30px;
    width: 600px;
    border-radius: 20px;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
    max-height: 90vh;
    overflow-y: auto;
  }
  
  .modal-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 16px;
  }
  
  .username {
    font-weight: 600;
    margin-bottom: 12px;
    color: #333;
  }
  
  .title-input {
    width: 100%;
    font-size: 18px;
    font-weight: bold;
    padding: 10px;
    margin-bottom: 10px;
    border: none;
    border-bottom: 1px solid #ccc;
    outline: none;
  }
  
  .content-input {
    width: 100%;
    resize: none;
    padding: 10px;
    font-size: 14px;
    margin-bottom: 10px;
    border: none;
    border-bottom: 1px solid #ccc;
    outline: none;
  }
  
  .image-preview {
    width: 100%;
    max-height: 300px;
    object-fit: contain;
    margin-top: 10px;
    border-radius: 12px;
  }
  
  .btn-submit {
    background-color: black;
    color: white;
    padding: 10px 20px;
    font-weight: 600;
    border: none;
    border-radius: 8px;
    cursor: pointer;
    margin-top: 16px;
  }
  
  .btn-cancel {
    background: none;
    border: none;
    font-weight: 500;
    font-size: 14px;
    cursor: pointer;
  }
  
  .error-msg {
    color: red;
    margin-top: 10px;
  }
  </style>