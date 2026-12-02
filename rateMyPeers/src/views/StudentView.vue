<script setup>
import NavBar from './NavBar.vue'

import { watch } from 'vue'
import { useUserStore } from '@/stores/userStore'
import { useReviewStore } from '@/stores/reviewStore'
import Review from '@/components/Review.vue'

const userStore = useUserStore()
const reviewStore = useReviewStore()

// loads reviews when the page opens AND whenever a different student is picked
watch(
  () => userStore.selectedStudent?.id,
  (id) => {
    if (id) reviewStore.getReviews(id)
  },
  { immediate: true },
)
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full p-20 flex-1">
    <!-- student selected -->
    <div v-if="userStore.selectedStudent">
      <div class="flex flex-col items-center text-center">
        <img
          :src="userStore.selectedStudent.profilePhotoUrl || '/circle.png'"
          class="h-30 w-30 mb-5 rounded-full object-cover"
          alt="profile photo"
        />
        <h1 class="text-4xl mb-2">
          {{ userStore.selectedStudent.firstName }} {{ userStore.selectedStudent.lastName }}
        </h1>
        <p class="text-lg mb-6">{{ userStore.selectedStudent.username }}</p>

        <RouterLink
          to="/review"
          class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700"
        >
          Leave a Review
        </RouterLink>
      </div>

      <div class="mt-12 max-w-3xl mx-auto">
        <h2 class="text-2xl mb-4">Reviews</h2>

        <Review v-for="item in reviewStore.userReviews" :key="item.id" :review="item" />

        <p v-if="reviewStore.userReviews.length === 0" class="text-center">
          No reviews for this student yet.
        </p>
      </div>
    </div>

    <!-- no student selected -->
    <div v-else class="flex justify-center items-center min-h-96">
      <div
        class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-solid border-transparent text-center"
      >
        <h1 class="text-3xl mb-4">No Student Selected</h1>
        <p>Use the search bar at the top to find a student.</p>
      </div>
    </div>
  </main>
</template>