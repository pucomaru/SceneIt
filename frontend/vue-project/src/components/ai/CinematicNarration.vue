<template>
  <div class="narration-wrapper">
    <h2 class="main-title">You Are the Director</h2>
    <textarea v-model="userInput" placeholder="키워드를 입력하세요." />
    <button @click="generateNarration">Make</button>

    <div v-if="narration" class="result">
      <h3>🎞️ This is Your Film</h3>
      <p>{{ narration }}</p>
      <audio v-if="audioUrl" :src="audioUrl" controls class="audio-player" />
    </div>
    <div v-if="posterUrl" class="poster-box">
      <h3>🎨 Movie Poster</h3>
      <img :src="posterUrl" alt="Generated Poster" class="poster-image" />
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import axios from '@/axios'

const userInput = ref('')
const narration = ref('')
const audioUrl = ref('')
const posterUrl = ref('')

const generateNarration = async () => {
  if (!userInput.value.trim()) {
    alert('키워드를 입력해주세요!')
    return
  }

  try {
    // 1단계: OpenAI로 예고편 대사 생성
    const narrationRes = await axios.post('/api/movies/ai/trailer-narration/', {
      text: userInput.value
    })
    narration.value = narrationRes.data.narration

    // 2단계: ElevenLabs TTS 요청
    const audioRes = await axios.post('/api/movies/ai/trailer-voice/', {
      text: narration.value
    })
    audioUrl.value = audioRes.data.audio_url

    // 3단계 : 이미지 생성 
    const posterRes = await axios.post('/api/movies/ai/poster-image/', {
      text: narration.value
    })
    posterUrl.value = posterRes.data.image_url

  } catch (err) {
    console.error(err)
    alert('줄거리/음성/포스터 생성 중 오류가 발생했습니다다.')
  }
}
</script>

<style scoped>
.narration-wrapper {
  max-width: 700px;
  margin: 80px auto;
  padding: 40px;
  background: #f4f4f4;
  border-radius: 12px;
  font-family: 'Poppins', sans-serif;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);  /* 약간의 음영 효과 */
  display: flex;
  flex-direction: column;
  gap: 12px;
}

textarea {
  width: 100%;
  padding: 14px;
  border-radius: 8px;
  font-size: 1rem;
  border: 0px;
  resize: none;
  min-height: 120px;
  box-sizing: border-box;
  background-color: white;
}

textarea:focus {
  outline: none;
  border: 1.5px solid #8B2A15;
  box-shadow: 0 0 0 3px rgba(154, 38, 23, 0.1);
}

button {
  align-self: flex-end;
  margin: 20px;
  padding: 10px 16px;
  border: none;
  background: #8B2A15;
  color: white;
  font-weight: bold;
  border-radius: 8px;
  cursor: pointer;
}

button:hover {
  background: #6f1f10;
}

.main-title {
  text-align: center;
  font-size: 1.5rem;
  font-weight: 600;
}

.result {
  padding: 16px;
  background: white;
  border-radius: 8px;
  border: 0px solid #ddd;
}

.audio-player {
  margin-top: 12px;
  width: 100%;
}

.poster-box {
  margin-top: 20px;
  text-align: center;
}

.poster-image {
  width: 100%;
  max-width: 100%;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

</style>
