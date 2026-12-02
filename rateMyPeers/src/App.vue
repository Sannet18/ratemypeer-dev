<script setup></script>

<template>
  <div id="root"><RouterView></RouterView></div>
</template>

<style>
html,
body,
* {
  font-family: 'Saira', sans-serif;
}
</style>

<style scoped>
#root {
  min-height: 100vh;
  width: 100%;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  background-image: url('/ernie.jpeg');
  background-size: cover;
  background-position: center;
}
</style>
