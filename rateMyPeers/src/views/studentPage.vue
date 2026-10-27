<script setup>

import { ref, computed } from 'vue'
import { useStore } from '../stores/store.js'

const store = useStore();


</script>

<template>

    <div>

        <img src="/circle.png" class="h-30 mb-7">
        <h1 class="text-4xl mb-5">Student Name</h1>
        <p class="text-lg">Student Username</p> <!--if not empty-->
        <p class="text-lg">Student Year</p> <!--if not empty-->
        <p class="text-lg">Student Major</p> <!--if not empty-->



    </div>

    <div class="mt-15">
        <RouterLink to="/review" class="text-xl bg-red-400 rounded-xl px-3 py-1 hover:text-white">Leave a Review</RouterLink><br>

        <!--v-for for however many reviews a user has, populate each instance using the data-->
        <RouterView name="review"></RouterView>
        <RouterView name="review"></RouterView>
        <RouterView name="review"></RouterView>
        
        <br>
        <button class="text-xl rounded-xl bg-red-400 px-3 py-1 hover:text-white">See More</button>

    </div>


</template>

<style scoped></style>