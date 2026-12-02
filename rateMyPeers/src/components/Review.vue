<script setup>
import { ref, computed } from 'vue'

// the review object passed in from the parent page
// expected fields: id, rating (1-5), keywords (array), message
const props = defineProps({
  review: {
    type: Object,
    required: true,
  },
})

// rating as a whole number from 0 to 5
// (protects against missing values, strings like "4", or numbers outside 1-5)
const rating = computed(() =>
  Math.max(0, Math.min(5, Math.round(Number(props.review.rating) || 0))),
)

// up to 3 keywords, skipping any empty ones ("" or null)
const keywords = computed(() => (props.review.keywords || []).filter(Boolean).slice(0, 3))

// colour of the stripe on the left, based on the rating
const edgeColor = computed(() => {
  if (rating.value >= 4) return 'border-l-green-600' // 4-5 stars
  if (rating.value >= 3) return 'border-l-yellow-500' // 3 stars
  return 'border-l-red-600' // 1-2 stars
})

// "Read more" for long reviews
const MAX_LENGTH = 160 // how many characters to show before cutting off
const expanded = ref(false) // true after the user clicks "Read more"

const isLong = computed(() => (props.review.message || '').length > MAX_LENGTH)

const shownMessage = computed(() =>
  isLong.value && !expanded.value
    ? props.review.message.slice(0, MAX_LENGTH).trimEnd() + '…'
    : props.review.message,
)
</script>

<template>
  <!-- the card thing-->
  <article
    class="rounded-r-xl rounded-l-md bg-[#ffc457] border-l-8 px-6 py-4 mt-4 shadow-sm"
    :class="edgeColor"
  >
    <!-- top row: the stars, keywords, report flag, allat -->
    <div class="flex items-center gap-3 flex-wrap">
      <!-- stars: filled ones in maroon, the rest faded (e.g. 3 = ★★★ + 2 faded) -->
      <span class="text-lg text-[#7d1920] tracking-tight" :aria-label="`${rating} out of 5 stars`"
        >{{ '★'.repeat(rating)
        }}<span class="text-black/20">{{ '★'.repeat(5 - rating) }}</span></span
      >

      <!-- keyword tags -->
      <span
        v-for="word in keywords"
        :key="word"
        class="text-xs bg-white/70 rounded-full px-2 py-0.5"
        >#{{ word }}</span
      >

      <!-- report flag-->
      <RouterLink
        :to="{ path: '/report', query: { reviewId: review.id } }"
        class="ml-auto text-xl text-gray-700 hover:text-red-700"
        title="Report this review"
        aria-label="Report this review"
        >⚐</RouterLink
      >
    </div>

    <!-- review message -->
    <p class="mt-2">
      {{ shownMessage }}

      <!-- only shows for long reviews; switches between the short and full text -->
      <button
        v-if="isLong"
        @click="expanded = !expanded"
        class="text-sm underline hover:text-red-700 cursor-pointer ml-1"
      >
        {{ expanded ? 'Show less' : 'Read more' }}
      </button>
    </p>
  </article>
</template>
