<script setup>

import { onMounted, watch} from 'vue'
import { useStore } from '../stores/store.js'
import Review from '../views/review.vue'

const store = useStore();

onMounted(() => {
    if (store.selectedStudent?.id) {
        store.getReviews(store.selectedStudent.id)
    }
})

watch(() => store.selectedStudent?.id, (newId) => {
  if (newId) {
    store.getReviews(newId)
  }
})


</script>

<template>

    <div v-if="store.selectedStudent">

        <img :src="store.selectedStudent.profilePhotoUrl || '/circle..png'" class="h-30 mb-7 rounded-full">
        <h1 class="text-4xl mb-5">{{ store.selectedStudent.firstName }} {{ store.selectedStudent.lastName }}</h1>
        <p class="text-lg">{{ store.selectedStudent.username }}</p>

    </div>
    <div v-else>
        <p>No student selected. Use the search bar to find a student.</p>
    </div>

    <div class="mt-15">
        <RouterLink to="/review" class="text-xl bg-red-400 rounded-xl px-3 py-1 hover:text-white">Leave a Review</RouterLink><br>

        <Review v-for="item in store.userReviews" :key="item.id" :review="item"></Review>

        <p v-if="store.userReviews.length === 0">No reviews for this student yet.</p>
        
        <br>
        <button class="text-xl rounded-xl bg-red-400 px-3 py-1 hover:text-white">See More</button>

    </div>


</template>

<style scoped></style>