<script setup>
import NavBar from './NavBar.vue'

import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { useReviewStore } from '@/stores/reviewStore'
import { useNotificationStore } from '@/stores/notificationStore'

const router = useRouter()
const userStore = useUserStore()
const reviewStore = useReviewStore()
const notificationStore = useNotificationStore()

// the student being reviewed (null if nobody was picked)
const student = computed(() => userStore.selectedStudent)

// keywords the user can pick from
// TODO: load these from the database instead of listing them here
const KEYWORD_OPTIONS = computed(() => reviewStore.allowedKeywords || [])

onMounted(async () => {
  const success = await reviewStore.getKeywords()

  if (!success) {
    errorMessage.value = 'Could not load available keywords.'
  }
})

const MAX_KEYWORDS = 5 //I set only the max on the front end side(I have to check it too on the backend)

// form fields
const rating = ref(0) // 0 = not picked yet
const hoverRating = ref(0) // star the mouse is over, for the preview
const keywords = ref([])
const message = ref('')

const errorMessage = ref('')
const isSending = ref(false)

// words for the stars
const ratingLabels = ['', 'Poor', 'Below average', 'Okay', 'Good', 'Excellent']

// the stars light up to the hovered star, or to the picked rating
const shownRating = computed(() => hoverRating.value || rating.value)

// add a keyword if it isn't picked yet, remove it if it is
function toggleKeyword(word) {
  if (keywords.value.includes(word)) {
    keywords.value = keywords.value.filter((k) => k !== word)
  } else if (keywords.value.length < MAX_KEYWORDS) {
    keywords.value.push(word)
  }
}

// form can be sent once there's a rating and a message
const isFormValid = computed(() => rating.value > 0 && message.value.trim() !== '')

async function handleReview() {
  if (!student.value) {
    errorMessage.value = 'No student selected.'
    return
  }
  if (!isFormValid.value) {
    errorMessage.value = 'Please pick a rating and write a message.'
    return
  }

  errorMessage.value = ''
  isSending.value = true

  try {
    const success = await reviewStore.sendReview({
      revieweeId: String(student.value.id),
      rating: rating.value,
      keywords: keywords.value,
      message: message.value.trim(),
    })

    if (success) {
      notificationStore.showSuccess('Review posted!')
      await reviewStore.getReviews(student.value.id) // reload so the new review shows
      router.push('/student') // back to the student's page
    } else {
      errorMessage.value = 'Could not post the review. Please try again.'
    }
  } catch (error) {
    errorMessage.value = 'Could not post the review. Please try again.'
  } finally {
    isSending.value = false
  }
}
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full flex-1 flex justify-center items-center px-5 py-6">
    <div class="flex justify-center items-center">
      <!-- nobody picked: send them to search -->
      <div
        v-if="!student"
        class="w-110 rounded-xl px-10 py-10 bg-[#ffc457] border-transparent border-3 text-center shadow-lg"
      >
        <h1 class="text-3xl mb-4">No Student Selected</h1>
        <p>Use the search bar at the top to find a student to review.</p>
      </div>

      <div v-else class="w-110 rounded-xl px-10 py-7 bg-[#ffc457] border-solid border-3">
        <!-- reviewd person -->
        <div class="flex items-center gap-4 mb-4">
          <img
            :src="student.profilePhotoUrl || '/circle.png'"
            class="h-14 w-14 rounded-full object-cover"
            alt="profile photo"
          />
          <div>
            <h1 class="text-2xl">Review {{ student.firstName }} {{ student.lastName }}</h1>
            <p class="text-sm text-gray-700">{{ student.username }}</p>
          </div>
        </div>

        <form @submit.prevent="handleReview" class="flex flex-col gap-4">
          <!-- star rating -->
          <div>
            <label class="block mb-1">Overall Rating</label>
            <div class="flex items-center gap-3">
              <!-- mouseleave resets the preview back to the picked rating -->
              <div class="flex" @mouseleave="hoverRating = 0">
                <button
                  v-for="n in 5"
                  :key="n"
                  type="button"
                  @click="rating = n"
                  @mouseenter="hoverRating = n"
                  class="text-4xl leading-none cursor-pointer transition-transform hover:scale-110"
                  :class="n <= shownRating ? 'text-[#7d1920]' : 'text-black/20'"
                  :aria-label="`${n} star${n > 1 ? 's' : ''}`"
                >
                  ★
                </button>
              </div>
              <span class="text-sm">{{ ratingLabels[shownRating] || 'Pick a rating' }}</span>
            </div>
          </div>

          <!-- the keyword things -->
          <div>
            <label class="block mb-1">
              Describe this student
              <span class="text-sm text-gray-700">
                (pick up to {{ MAX_KEYWORDS }} · {{ keywords.length }}/{{ MAX_KEYWORDS }})
              </span>
            </label>
            <div class="flex flex-wrap gap-2">
              <!-- picked chips are maroon; others grey out once MAX_KEYWORDS are picked -->
              <button
                v-for="word in KEYWORD_OPTIONS"
                :key="word"
                type="button"
                @click="toggleKeyword(word)"
                :disabled="!keywords.includes(word) && keywords.length >= MAX_KEYWORDS"
                class="rounded-full px-3 py-1 text-sm border-2 border-[#7d1920] cursor-pointer disabled:opacity-40 disabled:cursor-not-allowed"
                :class="
                  keywords.includes(word)
                    ? 'bg-[#7d1920] text-white'
                    : 'bg-white/70 text-[#7d1920] hover:bg-white'
                "
              >
                {{ keywords.includes(word) ? '✓ ' : '' }}{{ word }}
              </button>
            </div>
          </div>

          <!-- message -->
          <div>
            <label for="messageInput">Your Review</label>
            <textarea
              id="messageInput"
              v-model="message"
              rows="4"
              class="field resize-none"
              placeholder="What was it like working with this student?"
            ></textarea>
          </div>

          <span v-if="errorMessage" class="text-red-800 text-xs">{{ errorMessage }}</span>

          <button
            type="submit"
            :disabled="!isFormValid || isSending"
            class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ isSending ? 'Posting...' : 'Submit Review' }}
          </button>

          <p class="text-sm text-center">
            Changed your mind?
            <RouterLink to="/student" class="underline hover:text-red-700">Go back</RouterLink>
          </p>
        </form>
      </div>
    </div>
  </main>
</template>

<style scoped>
/* same input style as the other forms */
.field {
  display: block;
  box-sizing: border-box;
  width: 100%;
  margin-top: 4px;
  padding: 6px 14px;
  border-radius: 12px;
  background-color: white;
}
</style>
