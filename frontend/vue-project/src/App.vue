<template>
  <div id="app">
    <NavBar v-if="showNav" />
    <router-view />
  </div>
</template>

<script setup>
import { useRoute } from 'vue-router'
import { computed } from 'vue'
import NavBar from '@/components/layout/NavBar.vue'
const route = useRoute()
const showNav = computed(() => route.name !== 'home') // 홈일 때는 숨김
</script>

<style>
/* @font-face {
  font-family: 'YWFT';
  src: url('@/assets/fonts/YWFT.otf') format('truetype');
}

html, body {
  margin: 0;
  padding: 0;
  background-color: #ccc;
}

.logo-text {
  font-family: 'YWFT', serif;
  font-size: 10vw;
  color: white;
} */

</style>

