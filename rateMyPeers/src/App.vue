<script setup></script>

<template>

<nav>
  <div class="links-left"></div>
  <div class="links-right">
    <RouterLink to="/signin">Login</RouterLink>
    <RouterLink to="/signup">Create Account</RouterLink>
  </div>
</nav>

<RouterView></RouterView>

</template>

<style scoped></style>
