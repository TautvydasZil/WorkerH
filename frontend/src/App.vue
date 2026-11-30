<template>
  <ToastContainer />
  <router-view v-slot="{ Component }">
    <Transition name="view-fade" mode="out-in">
      <component :is="Component" />
    </Transition>
  </router-view>
</template>

<script setup>
import ToastContainer from './components/ToastContainer.vue'
</script>
