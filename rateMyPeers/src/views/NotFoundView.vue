<script setup>
import NavBar from './NavBar.vue'
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <div class="h-155">
      <h1 class="text-2xl">Sorry, This Page Doesn't Exist</h1>
      <br />

      <RouterLink class="hover:text-white" to="/">Redirect to Landing Page</RouterLink>
    </div>
  </main>
</template>

<style scoped></style>
