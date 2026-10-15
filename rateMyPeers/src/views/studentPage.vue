<script setup>

import { ref, computed } from 'vue'

const studentName = ref('John Doe')

</script>

<template>

    <h1>studentName.value</h1>

    <RouterView></RouterView>

</template>

<style scoped></style>