<template>
  <div class="rating-list-wrapper">
    <h3 class="review-title">유저 리뷰</h3>

    <template v-if="ratings.length > 0">
      <div class="slider-container">
        <button @click="prevSlide" class="arrow left">◀</button>
        <div class="slider">
          <div
            class="review-card"
            v-for="(rating, index) in visibleRatings"
            :key="rating?.id || `placeholder-${index}`"
            :class="{ invisible: !rating }"
          >
            <template v-if="rating">
              <div class="review-header">
                <img
                  :src="rating.profile_image_url || defaultProfileImage"
                  class="review-avatar"
                  alt="user profile"
                />
                <span class="review-username">{{ rating.nickname || rating.username }}</span>
                <div class="review-stars-inline" v-if="editingId !== rating.id">
                  <template v-for="n in 5" :key="n">
                    <img v-if="rating.score >= n" :src="starFull" class="star-img" />
                    <img v-else-if="rating.score >= n - 0.5" :src="starHalf" class="star-img" />
                    <span v-else class="star-empty"></span>
                  </template>
                </div>
              </div>

              <div v-if="editingId === rating.id" class="review-edit-form">
                <div class="stars">
                  <div v-for="i in 5" :key="i" class="star-container">
                    <div class="half left" @click="editedScore = Number(i - 0.5)"></div>
                    <div class="half right" @click="editedScore = Number(i)"></div>
                    <img v-if="editedScore >= i" :src="starFull" class="star-img" />
                    <img v-else-if="editedScore >= i - 0.5" :src="starHalf" class="star-img" />
                    <img v-else :src="starHalf" class="star-img empty" />
                  </div>
                  <span class="score-text">({{ editedScore.toFixed(1) }}점)</span>
                </div>
                <textarea v-model="editedContent" rows="3" class="review-edit-textarea" />
                <p v-if="isEditedTouched && isEditedContentTooShort" class="warning-text with-icon">
                  <span class="icon">❗</span> 리뷰는 2자 이상이어야 합니다.
                </p>
              </div>

              <p v-else class="review-content">{{ rating.content }}</p>

              <div v-if="myUserId === rating.user_id" class="review-actions">
                <template v-if="editingId === rating.id">
                  <button @click="saveEditedReview"> 저장 </button>
                  <button @click="editingId = null"> 취소 </button>
                </template>
                <template v-else>
                  <button @click="editReview(rating.id)">수정</button>
                  <button @click="deleteReview(rating.id)">삭제</button>
                </template>
              </div>
            </template>
          </div>
        </div>
        <button @click="nextSlide" class="arrow right">▶</button>
      </div>
    </template>

    <template v-else>
      <p class="no-review">아직 작성된 리뷰가 없습니다. 첫 리뷰를 남겨보세요!</p>
    </template>
  </div>
</template>
<script setup>
import { ref, onMounted, computed, defineExpose, watch } from 'vue'
import axios from '@/axios'
import starFull from '@/assets/images/star-full.png'
import starHalf from '@/assets/images/star-half.png'
import defaultProfileImage from '@/assets/images/image.png'

const props = defineProps({ movieDbId: Number })
const ratings = ref([])
const myUserId = Number(localStorage.getItem('user_id'))
const currentSlide = ref(0)
const cardsPerSlide = 3
const editingId = ref(null)
const editedScore = ref(1.0)
const editedContent = ref('')

console.log('✅ 내 ID:', myUserId)


const isEditedContentTooShort = computed(() => editedContent.value.trim().length < 2)
const isEditedTouched = ref(false)
watch(editedContent, (val) => {
  if (!isEditedTouched.value && val.trim().length > 0) {
    isEditedTouched.value = true
  }
})

const visibleRatings = computed(() => {
  const start = currentSlide.value * cardsPerSlide
  const slice = ratings.value.slice(start, start + cardsPerSlide)
  const filler = cardsPerSlide - slice.length
  return [...slice, ...Array(filler).fill(null)]
})

const fetchRatings = async () => {
  if (!props.movieDbId) return
  try {
    const res = await axios.get(`/api/movies/${props.movieDbId}/ratings/`)
    ratings.value =[...res.data]
  } catch (err) {
    console.error('리뷰 불러오기 실패:', err)
  }
}

const editReview = (ratingId) => {
  const rating = ratings.value.find(r => r.id === ratingId)
  if (rating) {
    editingId.value = ratingId
    editedScore.value = Number(rating.score)
    editedContent.value = rating.content
  }
}

const saveEditedReview = async () => {
  if (isEditedContentTooShort.value) {
    isEditedTouched.value = true
    return
  }

  try {
    const token = localStorage.getItem('access_token')
    await axios.put(`/api/movies/ratings/${editingId.value}/`, {
      score: editedScore.value,
      content: editedContent.value
    }, {
      headers: { Authorization: `Bearer ${token}` }
    })
    editingId.value = null
    editedContent.value = ''
    editedScore.value = 1.0
    isEditedTouched.value = false
    fetchRatings()
  } catch (err) {
    alert('리뷰 수정 실패!')
    console.error(err)
  }
}

const deleteReview = async (ratingId) => {
  if (!confirm('정말 삭제하시겠습니까?')) return
  try {
    await axios.delete(`/api/movies/ratings/${ratingId}/`)
    ratings.value = ratings.value.filter(r => r.id !== ratingId)
    editedScore.value = 1.0
    editedContent.value = ''
    editingId.value = null
  } catch (err) {
    alert('삭제 실패')
  }
}

const nextSlide = () => {
  const max = Math.floor((ratings.value.length - 1) / cardsPerSlide)
  if (currentSlide.value < max) currentSlide.value++
}
const prevSlide = () => {
  if (currentSlide.value > 0) currentSlide.value--
}

onMounted(fetchRatings)
watch(
  () => props.movieDbId,
  (newId) => {
    if (newId) {
      fetchRatings()
    }
  },
  { immediate: true }
)
defineExpose({ fetchRatings })
</script>

<style scoped>
.rating-list-wrapper {
  margin-top: 2rem;
  padding: 1rem 0;
}
.review-title {
  font-size: 1.4rem;
  font-weight: bold;
  margin-left: 2.5rem;
}
.slider-container {
  display: flex;
  align-items: flex-start;
  position: relative;
  padding: 0 2rem;
}
.slider {
  display: flex;
  width: 100%;
  gap: 1rem;
  justify-content: space-between;
}
.review-card {
  width: calc((100% - 2rem) / 3);
  flex: 0 0 auto;
  min-height: 210px;
  height: auto;
  background: white;
  border-radius: 12px;
  padding: 2rem 1rem 1.5rem; 
  box-shadow: 0 4px 12px rgba(0,0,0,0.1);
  display: flex;
  flex-direction: column;
  justify-content: flex-start;
  box-sizing: border-box;
  transition: opacity 0.3s ease;
}
.invisible {
  opacity: 0;
  visibility: hidden;
  pointer-events: none;
}
.review-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  margin-bottom: 0.5rem;
  justify-content: flex-start;
  gap: 8px; 
}
.review-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  object-fit: cover;
}
.review-username {
  font-weight: bold;
  
  max-width: 100%;        /* 너비 제한 */
  white-space: nowrap;    /* 줄바꿈 방지 */
  overflow: hidden;       /* 넘친 내용 숨김 */
  text-overflow: ellipsis;
}
.review-stars-inline {
  display: flex;
  align-items: center;
  gap: 2px;
}
.star-img {
  width: 20px;
  height: 20px;
}
.star-empty {
  width: 20px;
  height: 20px;
  background-color: transparent;
  display: inline-block;
}
.review-edit-form .stars {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}
.review-edit-form .star-container {
  position: relative;
  width: 24px;
  height: 24px;
  margin-right: 4px;
}
.review-edit-form .star-img {
  width: 100%;
  height: 100%;
}
.review-edit-form .star-img.empty {
  filter: grayscale(1) brightness(1.4);
  opacity: 0.3;
}
.review-edit-form .half {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 50%;
  z-index: 2;
}
.review-edit-form .left {
  left: 0;
}
.review-edit-form .right {
  right: 0;
}
.review-edit-form .score-text {
  margin-left: 10px;
  font-weight: bold;
}
.review-edit-textarea {
  width: 100%;
  font-size: 0.95rem;
  padding: 0.4rem 0.6rem;
  line-height: 1.4;
  border-radius: 6px;
  border: 1px solid #ccc;
  resize: none;
  margin-top: 0.3rem;
  margin-bottom: 0.5rem;
  max-height: 80px;
  box-sizing: border-box;
}
.review-content {
  flex-grow: 1;
  font-size: 0.95rem;
  margin-top: 0.4rem;
  margin-bottom: 0.5rem;
  white-space: pre-wrap;
}
.review-actions {
  margin-top: auto;
  display: flex;
  justify-content: flex-end;
  gap: 6px;
  flex-wrap: wrap;  
}
.review-actions button {
  padding: 4px 10px;
  font-size: 0.85rem;
  border-radius: 6px;
  background: #eee;
  border: none;
  cursor: pointer;
  white-space: nowrap; 
}
.arrow {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0 0.5rem;
  color: #555;
}
.arrow:hover {
  color: black;
}
.warning-text.with-icon {
  color: #d32f2f;
  font-size: 0.85rem;
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 6px;
  font-weight: 500;
}
.icon {
  font-size: 1rem;
}
</style>