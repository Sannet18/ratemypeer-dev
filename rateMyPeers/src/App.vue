<script setup>



</script>


<template>

<div class="app">


<nav class="bg-[#69151a] h-20 flex justify-between items-center">

  <div>
    <p>logo</p>
  </div>

  <div>
    <input placeholder="Search Bar" class="border-dashed border-2">
  </div>

  <div class="links-right">
    <RouterLink class="bg-[#7d1920] text-white text-md p-6 align-center border-dashed border-2 rounded-md mr-5 mt-5 hover:bg-[#9e2028]" to="/signin">Login</RouterLink>
    <RouterLink class="bg-[#7d1920] text-white text-md p-6 align-center border-dashed border-2 rounded-md mr-5 mt-5 hover:bg-[#9e2028]" to="/signup">Create Account</RouterLink>
    <!--needs v-if statements to handle when visible/usable-->
    <RouterLink class="bg-[#7d1920] text-white text-md p-6 align-center border-dashed border-2 rounded-md mr-5 mt-5 hover:bg-[#9e2028]" to="/">Logout</RouterLink>
    <RouterLink class="bg-[#7d1920] text-white text-md p-6 align-center border-dashed border-2 rounded-md mr-5 mt-5 hover:bg-[#9e2028]" to="/">View Account</RouterLink> <!--change to profile picture-->
  </div>

</nav>

<main class="bg-[#fcd895] h-full w-full p-20">
  <RouterView></RouterView>
</main>

</div>

</template>


<style scoped>

html, body, * {
  margin: 0;
  padding: 0;
  font-family: "Saira", sans-serif;
}

.app {
  height: 100vh;
  width: 100vw;
  justify-self: center;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  position: relative;
  max-height: 100%;
}

.links-right {
    padding: 20px;
    margin-right: 10px;
    display: flex;
    justify-content: flex-end;
    gap: 10px;
}

</style>
