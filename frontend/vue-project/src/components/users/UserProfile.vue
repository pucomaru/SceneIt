<template>
  <div class="profile-card">
    <!-- ✅ 내 프로필일 때만 이미지 수정 가능 -->
    <label v-if="isMe" class="avatar-wrapper">
      <img
        class="avatar"
        :src="user.profile_image_url ? fullImageUrl : defaultImage"
        alt="프로필 이미지"
      />
      <div class="avatar-overlay">✏️</div>
      <input type="file" accept="image/*" @change="uploadImage" hidden />
    </label>

    <!-- ✅ 남의 프로필일 땐 클릭 불가 이미지 -->
    <img
      v-else
      class="avatar"
      :src="user.profile_image_url ? fullImageUrl : defaultImage"
      alt="프로필 이미지"
    />

    <div class="nickname-container">
      <template v-if="isMe && editingNickname">
        <input v-model="editedNickname" class="nickname-input" />
        <button @click="saveNickname" class="save-btn">✔</button>
      </template>
      <template v-else>
        <div class="nickname-display">
          <h2>{{ user.nickname }}</h2>
          <img
            v-if="isMe"
            src="@/assets/images/pencil.png"
            class="edit-icon-image"
            @click="editingNickname = true"
          />
        </div>
      </template>
    </div>

    <div class="follow-info">
      <span class="clickable" @click="goToFollowList('followers')">팔로워: {{ followerCount }}</span>
      <span class="clickable" @click="goToFollowList('followings')">팔로잉: {{ followingCount }}</span>
    </div>

    <!-- ✅ 남의 프로필일 때만 팔로우 버튼 -->
    <button v-if="!isMe" @click="toggleFollow" class="follow-btn">
      {{ isFollowing ? '언팔로우' : '팔로우' }}
    </button>
  </div>
</template>

<script setup>
import defaultProfileImage from '@/assets/images/image.png'
import { computed, ref, watch } from 'vue'
import axios from '@/axios'
import { useRouter } from 'vue-router'

const router = useRouter()

const props = defineProps({
  user: Object,
  followerCount: Number,
  followingCount: Number,
  isMe: Boolean,
  isFollowingInit: Boolean,
})

const isFollowing = ref(props.isFollowingInit)

const defaultImage = computed(() => defaultProfileImage)

const fullImageUrl = computed(() =>
  props.user.profile_image_url.startsWith('http')
    ? props.user.profile_image_url
    : `http://localhost:8000${props.user.profile_image_url}`
)

const toggleFollow = async () => {
  try {
    const token = localStorage.getItem('access_token')
    const res = await axios.post(`/api/accounts/${props.user.id}/follow/`, null, {
      headers: { Authorization: `Bearer ${token}` },
    })
    isFollowing.value = res.data.followed
  } catch (err) {
    console.error('팔로우 실패:', err)
    alert('팔로우 처리 실패')
  }
}

const goToFollowList = (type) => {
  router.push({ name: 'UserFollowList', query: { type } })
}

const uploadImage = async (e) => {
  const file = e.target.files[0]
  if (!file) return

  const formData = new FormData()
  formData.append('profile_image', file)

  try {
    const res = await axios.patch('/api/accounts/mypage/profile-image/', formData, {
      headers: {
        Authorization: `Bearer ${localStorage.getItem('access_token')}`,
        'Content-Type': 'multipart/form-data',
      },
    })

    props.user.profile_image_url = res.data.profile_image_url
    alert('프로필 이미지가 변경되었습니다!')
  } catch (err) {
    console.error('이미지 업로드 실패:', err)
    alert('업로드 실패!')
  }
}

// ✅ 닉네임 수정 관련
const editingNickname = ref(false)
const editedNickname = ref('')

// 👉 현재 닉네임을 input에 자동 반영
watch(() => props.user.nickname, (newVal) => {
  editedNickname.value = newVal
}, { immediate: true })

const saveNickname = async () => {
  if (!editedNickname.value.trim()) {
    alert('닉네임을 입력해주세요.')
    return
  }
  try {
    const token = localStorage.getItem('access_token')
    await axios.put('/api/accounts/update-nickname/', {
      nickname: editedNickname.value,
    }, {
      headers: { Authorization: `Bearer ${token}` },
    })
    props.user.nickname = editedNickname.value
    editingNickname.value = false
    alert('닉네임이 성공적으로 변경되었습니다!')
  } catch (err) {
    console.error('닉네임 변경 실패:', err)
    alert('닉네임 변경 중 오류 발생')
  }
}
</script>

<style scoped>
.profile-card {
  background: #eeeeee;
  color: #222;
  padding: 60px 20px;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.08);
  text-align: center;
  font-family: 'Poppins', sans-serif;
}

.avatar-wrapper {
  position: relative;
  display: inline-block;
  width: 200px;
  height: 200px;
  border-radius: 50%;
  overflow: hidden;
  cursor: pointer;
}

.avatar {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.35);
  color: white;
  font-size: 24px;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: 0.3s ease;
  pointer-events: none;
  border-radius: 50%;
}

.avatar-wrapper:hover .avatar-overlay {
  opacity: 1;
}

.nickname-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 8px;
  margin-bottom: 10px;
}

.nickname-display {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.nickname-input {
  font-size: 22px;
  padding: 4px 8px;
  border: 1px solid #ccc;
  border-radius: 6px;
  text-align: center;
  font-family: 'Poppins', sans-serif;
}

.save-btn {
  border: none;
  background: transparent;
  font-size: 22px;
  cursor: pointer;
}

.edit-icon-image {
  width: 22px;
  height: 22px;
  cursor: pointer;
  opacity: 0.7;
}

.edit-icon-image:hover {
  opacity: 1;
}

.follow-info {
  margin-top: 16px;
  display: flex;
  justify-content: center;
  gap: 40px;
  font-size: 14px;
  color: #444;
}

.clickable {
  cursor: pointer;
}

.clickable:hover {
  color: #000;
  font-weight: 500;
}

.follow-btn {
  margin-top: 20px;
  background-color: #f5f5f5;
  color: #333;
  padding: 10px 20px;
  border-radius: 8px;
  border: 1px solid #ccc;
  cursor: pointer;
  font-weight: 500;
  transition: all 0.3s;
}

.follow-btn:hover {
  background-color: #e0e0e0;
}
</style>
