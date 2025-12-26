<template>
  <div class="rating-form">
    <h3>리뷰 작성하기</h3>

    <!-- 별점 클릭 (0.5 단위) -->
    <div class="stars">
      <div v-for="i in 5" :key="i" class="star-container">
        <div class="half left" @click="setScore(i - 0.5)"></div>
        <div class="half right" @click="setScore(i)"></div>
        <img
          v-if="score >= i"
          src="@/assets/images/star-full.png"
          class="star-img"
        />
        <img
          v-else-if="score >= i - 0.5"
          src="@/assets/images/star-half.png"
          class="star-img"
        />
        <img
          v-else
          src="@/assets/images/star-half.png"
          class="star-img empty"
        />
      </div>
      <span class="score-text">({{ score.toFixed(1) }}점)</span>
    </div>

    <!-- 리뷰 입력 -->
    <div class="review-wrapper">
      <div class="textarea-container">
        <textarea
          v-model="content"
          placeholder="별점과 함께 리뷰를 남겨보세요."
          rows="3"
        ></textarea>

        <!-- 빨간 경고 문구 + 느낌표 -->
        <p v-if="isTouched && isContentTooShort" class="warning-text with-icon">
          <span class="icon">❗</span> 리뷰는 2자 이상이어야 합니다.
        </p>
      </div>

      <!-- 등록 버튼 -->
      <button
        @click="submitReview"
        class="submit-btn"
        :disabled="isContentTooShort"
      >
        등록
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import axios from '@/axios'
import { useRoute } from 'vue-router'

const score = ref(1.0)
const content = ref('')
const showValidation = ref(false)
const isContentTooShort = computed(() => content.value.trim().length < 2)
const isTouched = ref(false)

watch(content, (val) => {
  if (!isTouched.value && val.trim().length > 0) {
    isTouched.value = true
  }
  if (val.trim().length >= 2) {
    showValidation.value = false
  }
})

const emit = defineEmits(['submitted'])
const route = useRoute()

const props = defineProps({
  movieDbId: Number,
  hasMyReview: Boolean
})

const submitReview = async () => {
  if (isContentTooShort.value) {
    showValidation.value = true
    return
  }

  try {
    const token = localStorage.getItem('access_token')
    await axios.post(`http://127.0.0.1:8000/api/movies/${props.movieDbId}/ratings/`, {
      score: score.value,
      content: content.value
    }, {
      headers: {
        Authorization: `Bearer ${token}`
      }
    })

    emit('submitted')
    score.value = 1.0
    content.value = ''
    showValidation.value = false
    isTouched.value = false 
  } catch (err) {
    console.error('리뷰 등록 실패:', err)
    alert(err.response?.data?.error || '리뷰 등록 중 오류 발생')
  }
}

const setScore = (value) => {
  score.value = value < 1 ? 1.0 : value
}
</script>

<style scoped>
.rating-form {
  width: 100%;
  padding: 2rem 0;
  max-width: 600px;
}

/* 별점 영역 */
.stars {
  display: flex;
  align-items: center;
  margin-bottom: 0.5rem;
}
.star-container {
  position: relative;
  width: 24px;
  height: 24px;
  margin-right: 4px;
}
.star-img {
  width: 100%;
  height: 100%;
}
.star-img.empty {
  filter: grayscale(1) brightness(1.4);
  opacity: 0.3;
}
.half {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 50%;
  z-index: 2;
}
.left { left: 0; }
.right { right: 0; }

.score-text {
  margin-left: 10px;
  font-weight: bold;
}

/* 리뷰 입력 영역 */
.review-wrapper {
  display: flex;
  justify-content: flex-end;
  align-items: flex-end;
  gap: 12px;
  margin-top: 10px;
  max-width: 600px;
}
.textarea-container {
  flex-grow: 1;
}
.textarea-container textarea {
  width: 100%;
  padding: 14px;
  border: 1.5px solid #ccc;
  border-radius: 8px;
  background-color: #f8f8f8;
  font-size: 12px;
  font-family: "Poppins", sans-serif;
  resize: none;
  box-sizing: border-box;
}
.textarea-container textarea:focus {
  outline: none;
  border-color: #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}

/* 경고 문구 */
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

/* 등록 버튼 */
.submit-btn {
  padding: 8px 14px;
  background-color: white;
  color: #444;
  border: 1px solid #ccc;
  border-radius: 10px;
  font-size: 0.95rem;
  font-weight: 500;
  cursor: pointer;
  height: fit-content;
  align-self: flex-end;
  margin-bottom: 7px;
}
.submit-btn:hover {
  background-color: #f9f9f9;
  border-color: #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}
</style>
