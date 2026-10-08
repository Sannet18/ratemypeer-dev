<script setup>



</script>


<template>

<div class="app">


<nav>
  <div></div>
  <div class="links-right">
    <RouterLink class="bg-gray-800" to="/signin">Login</RouterLink>
    <RouterLink to="/signup">Create Account</RouterLink>
  </div>
</nav>

<main>
  <RouterView></RouterView>
</main>

</div>

</template>


<style scoped>

html, body, * {
  margin: 0;
  padding: 0;
}

.app {
  height: 100vh;
  width: 100vw;
  justify-self: center;
  box-sizing: border-box;
  padding: 20px;
  display: flex;
  flex-direction: column;
  position: relative;
  max-height: 100%;
}

nav {
  background-color: #61131b;
  height: 80px;
}

main {
  background-color: #fadb87;
  height: 100%;
}

.links-right {
    padding: 20px;
    margin-right: 10px;
    display: flex;
    justify-content: flex-end;
    gap: 10px;
}

</style>
