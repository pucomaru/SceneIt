<template>
    <div class="detail-container" v-if="post">
      <div class="detail-card">
        <!-- 왼쪽 컨텐츠 -->
        <div class="detail-left">
          <div class="author-header">
            <img class="avatar" :src="getProfileImageUrl(post)" alt="author" />
            <div class="author-info">
              <strong class="username">{{ post.author?.username }}</strong>
              <span class="created-at">{{ formatDate(post.created_at) }}</span>
            </div>
          </div>
  
          <h2 class="post-title">{{ post.title }}</h2>
          <p class="post-content">{{ post.content }}</p>
  
          <img v-if="post.image" class="post-image" :src="post.image" alt="post image" />
  
          <div class="stats">
            <span>❤️ {{ post.like_count }}</span>
            <span>💬 {{ comments.length }}</span>
          </div>
  
          <input v-model="newComment" placeholder="댓글을 남겨보세요." class="comment-input" />
          <button @click="submitComment" class="submit-btn">댓글 작성</button>
        </div>
  
        <!-- 오른쪽 댓글 목록 -->
        <div class="detail-right">
          <h3 class="comment-title">댓글</h3>
          <ul class="comment-list">
            <li v-for="comment in comments" :key="comment.id" class="comment-item">
              <p><strong>{{ comment.username }}</strong></p>
              <p>{{ comment.content }}</p>
            </li>
          </ul>
        </div>
      </div>
    </div>
</template>
  
  
<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import axios from '@/axios'
import defaultProfileImage from '@/assets/images/image.png'


const route = useRoute()
const postId = route.params.id

const post = ref(null)
const comments = ref([])
const newComment = ref('')
const liked = ref(false)
const currentUser = localStorage.getItem('username')  // 또는 사용자 정보 API에서 가져온 username
const editingComment = ref(null)
const editContent = ref('')

const getProfileImageUrl = (post) => {
  const imagePath = post.author?.profile_image || ''
  if (!imagePath || imagePath.trim() === '') {
    return defaultProfileImage
  }
  return imagePath.startsWith('http')
    ? imagePath
    : `http://localhost:8000/media/${imagePath}`
}


function startEdit(comment) {
editingComment.value = comment
editContent.value = comment.content
}

function formatDate(dt) {
    return new Date(dt).toLocaleString()
  }
  async function fetchDetail() {
  const res = await axios.get(`/api/community/posts/${postId}/`)
  post.value = res.data.post
  comments.value = res.data.comments

  // 현재 유저가 좋아요한 글인지 여부 확인
const user = localStorage.getItem('username')  // 또는 백엔드에서 user.username 비교
liked.value = res.data.post_likes?.includes(user)  // 또는 post에서 liked_by_me 여부 보내도록 구현 가능
}

async function toggleLike() {
  try {
    const res = await axios.post(`/api/community/posts/${postId}/like/`)
    liked.value = res.data.liked
  } catch (err) {
    console.error('좋아요 토글 실패:', err)
  }
}

async function submitEdit() {
  if (!editingComment.value) return
  const id = editingComment.value.id
  try {
    const res = await axios.put(`/api/community/comments/${id}/`, { content: editContent.value })
    const idx = comments.value.findIndex(c => c.id === id)
    if (idx !== -1) comments.value[idx].content = res.data.content
    editingComment.value = null
    editContent.value = ''
  } catch (e) {
    console.error('댓글 수정 실패:', e)
  }
}

async function deleteComment(id) {
  if (!confirm('정말 삭제하시겠습니까?')) return
  try {
    await axios.delete(`/api/community/comments/${id}/`)
    comments.value = comments.value.filter(c => c.id !== id)
  } catch (e) {
    console.error('댓글 삭제 실패:', e)
  }
}
  

  onMounted(async () => {
    try {
      const res = await axios.get(`/api/community/posts/${postId}/`)
      post.value = res.data.post
      comments.value = res.data.comments
    } catch (e) {
      console.error(e)
    }
  })
  
  async function submitComment() {
    if (!newComment.value.trim()) return
  
    try {
      const res = await axios.post(`/api/community/posts/${postId}/comments/`, {
        content: newComment.value,
      })
      comments.value.push(res.data)
      newComment.value = ''
    } catch (e) {
      console.error(e)
    }
  }
</script>

<style scoped> 
.detail-container {
    background-color: #eee;
    min-height: 100vh;
    padding: 40px;
    display: flex;
    justify-content: center;
  }
  
  .detail-card {
    display: flex;
    width: 100%;
    max-width: 960px;
    background-color: #fff;
    border-radius: 16px;
    box-shadow: 0 0 8px rgba(0, 0, 0, 0.1);
    overflow: hidden;
  }
  
  .detail-left {
    flex: 3;
    padding: 32px;
  }
  
  .detail-right {
    flex: 2;
    padding: 32px;
    border-left: 1px solid #ddd;
    background-color: #fcfcfc;
  }
  
  .author-header {
    display: flex;
    align-items: center;
    margin-bottom: 16px;
  }
  
  .avatar {
    width: 48px;
    height: 48px;
    border-radius: 50%;
    object-fit: cover;
    margin-right: 12px;
  }
  
  .username {
    font-weight: 600;
    font-size: 16px;
  }
  
  .created-at {
    font-size: 12px;
    color: #888;
  }
  
  .post-title {
    font-size: 20px;
    font-weight: bold;
    margin: 16px 0 8px;
  }
  
  .post-content {
    font-size: 15px;
    color: #333;
    margin-bottom: 16px;
    white-space: pre-line;
  }
  
  .post-image {
    width: 100%;
    border-radius: 12px;
    margin-bottom: 16px;
  }
  
  .stats {
    display: flex;
    gap: 16px;
    font-size: 14px;
    margin-bottom: 16px;
    color: #666;
  }
  
  .comment-input {
    width: 100%;
    padding: 10px 14px;
    border: 1px solid #ccc;
    border-radius: 24px;
    margin-bottom: 12px;
  }
  
  .submit-btn {
    background-color: black;
    color: white;
    padding: 8px 16px;
    border-radius: 8px;
    border: none;
    cursor: pointer;
  }
  
  .comment-title {
    font-size: 16px;
    font-weight: bold;
    margin-bottom: 16px;
  }
  
  .comment-list {
    list-style: none;
    padding: 0;
  }
  
  .comment-item {
    margin-bottom: 12px;
    font-size: 14px;
    border-bottom: 1px solid #eee;
    padding-bottom: 8px;
  }
</style> 
  