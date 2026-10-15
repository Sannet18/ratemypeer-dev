<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter();
const route = useRoute();
const formData = reactive({
    keyword1: "",
    keyword2: "",
    heyword3: "",
    rating1: 0,
    rating2: 0,
    rating3: 0,
    sentenceReview: "",
})

const isFormFilled = computed(() => {
    return Object.values(formData).every(val => val.trim() !== '')
})

</script>

<template>

<div class="flex justify-center items-center">

<div class="h-100 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Fill Out a Report Ticket</h1><br>
    <form>

        <label for="keywords">Select 3 Keywords to Describe this Student</label><br>
        <input type="text" v-model="formData.keyword1" class="bg-white">
        <input type="text" v-model="formData.keyword2" class="bg-white">
        <input type="text" v-model="formData.keyword3" class="bg-white"><br>

        <label for="rating1">Procrastination out of 5</label><br>
        <input type="number" v-model="formData.rating1" class="bg-white"><br>

        <label for="rating2">... out of 5</label><br>
        <input type="number" v-model="formData.rating2" class="bg-white"><br>

        <label for="rating3">... out of 5</label><br>
        <input type="number" v-model="formData.rating3" class="bg-white"><br>

        <label for="sentenceReview">Additional Information</label><br>
        <input type="text" v-model="formData.sentenceReview" class="bg-white"><br>


        <button @click.prevent="handleReview" :disabled="!isFormFilled" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Submit Review</button>

    </form>

    </div> 

</div>

</div>

</template>

<style scoped></style>