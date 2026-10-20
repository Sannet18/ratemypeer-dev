<script setup>

import { ref, computed } from 'vue'

const studentName = ref('John Doe')

</script>

<template>

    <div>

        <!--remove after testing-->
        <RouterLink to="/home">Test Home Page</RouterLink><br>
        <RouterLink to="/review">Test Review Ticket</RouterLink><br>
        <RouterLink to="/report">Test Report Ticket</RouterLink><br>

        <h1>Student Name</h1>

    </div>

    <div>
        <!--v-for for however many reviews a user has, populate each instance using the data-->
        <RouterView name="review"></RouterView>

    </div>

</template>

<style scoped></style>