<script setup>

import { useStore } from '../stores/store.js'
const store = useStore();

defineProps({
  review: {
    type: Object,
    required: true
  }
})

</script>

<template>

<div class="flex justify-start">

<div class="w-[95%] rounded-xl px-10 py-8 mt-10 bg-[#ffc457] border-solid border-3 flex justify-start items-start">

    <div class="flex-row">

        <div class="flex gap-5">
            <h1 class="text-3xl">Student Review</h1>
            <RouterLink class="justify-self-end text-4xl mb-5 hover:text-white" :to="{ path: '/report', query: { reviewId: review.id } }">⚐</RouterLink> <!--send report info into the report-->
        </div>

        <div v-if="review.keywords" class="flex gap-5 mb-5">
            <p v-if="review.keywords[0]" class="bg-red-400 rounded-xl px-3 py-1">{{ review.keywords[0] }}1</p>
            <p v-if="review.keywords[1]" class="bg-red-300 rounded-xl px-3 py-1">{{ review.keywords[1] }}2</p>
            <p v-if="review.keywords[2]" class="bg-red-500 rounded-xl px-3 py-1">{{ review.keywords[2] }}3</p>
        </div>

        <p class="text-xl mb-5">Overall Rating: {{ review.rating }}</p>

        <p class="text-xl">Review: {{ review.message }}</p>

    </div> 

</div>

</div>

</template>

<style scoped></style>