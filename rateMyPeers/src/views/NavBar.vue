<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/stores/userStore'
import { useReviewStore } from '@/stores/reviewStore'
import { useNotificationStore } from '@/stores/notificationStore'

const userStore = useUserStore()
const reviewStore = useReviewStore()
const notificationStore = useNotificationStore()
const route = useRoute()
const router = useRouter()

// which pages show what
const guestPages = ['/', '/signup', '/verify', '/signin']
const authPages = ['/home', '/student', '/account', '/review', '/report']
const noSearchPages = ['/signin', '/verify', '/signup', '/account']

const isGuestPage = computed(() => guestPages.includes(route.path))
const isAuthPage = computed(() => authPages.includes(route.path))
const showSearchBar = computed(() => !noSearchPages.includes(route.path))

const search = ref('')
const showResults = ref(false)

const hasSearch = computed(() => search.value.trim() !== '')

async function handleSearch() {
  await userStore.findUser(search.value)
  showResults.value = true
}

function clearSearch() {
  search.value = ''
  userStore.searchResults = []
  showResults.value = false
}

async function selectStudent(student) {
  userStore.selectedStudent = student
  clearSearch()
  await reviewStore.getReviews(student.id)
  router.push('/student')
}

const showNotifs = ref(false)

function toggleNotifs() {
  showNotifs.value = !showNotifs.value
}

function closeNotifs() {
  showNotifs.value = false
  notificationStore.markAllRead()
}

function timeAgo(time) {
  const mins = Math.floor((Date.now() - time) / 60000)
  if (mins < 1) return 'just now'
  if (mins < 60) return `${mins}m ago`
  const hours = Math.floor(mins / 60)
  if (hours < 24) return `${hours}h ago`
  return `${Math.floor(hours / 24)}d ago`
}

function goToAccount() {
  userStore.getProfile()
  router.push('/account')
}

const showConfirm = ref(false)

function signOut() {
  userStore.signOut()
  notificationStore.clearAll()
  showConfirm.value = false
  router.push('/')
}

const navButton =
  'bg-[#7d1920] text-white px-3 py-2 rounded-lg whitespace-nowrap hover:bg-[#9e2028] cursor-pointer'
</script>

<template>
  <nav class="bg-[#69151a] h-20 flex items-center gap-4 px-5">
    <div class="flex items-center shrink-0">
      <img src="/Bridgewater-College-BC-Mark.png" class="h-13" alt="Bridgewater College logo" />

      <RouterLink
        :to="userStore.isAuth ? '/home' : '/'"
        class="hidden md:inline text-white text-xl ml-5 whitespace-nowrap"
      >
        RateMyPeers
      </RouterLink>
    </div>

    <div v-if="showSearchBar" class="relative flex-1 min-w-0 max-w-md mx-auto">
      <form @submit.prevent="handleSearch">
        <input
          v-model="search"
          @input="handleSearch"
          @focus="showResults = true"
          @blur="showResults = false"
          type="search"
          placeholder="Jane Doe"
          class="w-full block text-black rounded-xl px-5 py-1 bg-white focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
        />
      </form>

      <ul
        v-if="showResults && hasSearch"
        class="absolute left-0 right-0 top-full mt-1 z-10 rounded-md overflow-hidden"
      >
        <li
          v-for="student in userStore.searchResults"
          :key="student.id"
          @mousedown.prevent="selectStudent(student)"
          class="flex items-center gap-3 px-4 py-2 bg-red-400 hover:bg-red-300 cursor-pointer"
        >
          <img :src="student.profilePhotoUrl || '/circle.png'" class="h-8 w-8 rounded-full" />
          <div>
            <p class="text-xl">{{ student.firstName }} {{ student.lastName }}</p>
            <p class="text-lg">{{ student.username }}</p>
          </div>
        </li>

        <li v-if="userStore.searchResults.length === 0" class="px-4 py-3 text-sm bg-red-400">
          No students found.
        </li>
      </ul>
    </div>

    <div class="flex justify-end items-center gap-3 shrink-0 ml-auto">
      <template v-if="isGuestPage">
        <RouterLink
          v-if="route.path !== '/signin'"
          to="/signin"
          class="text-white text-lg px-2 py-2 whitespace-nowrap hover:text-[#ffc457]"
        >
          Log In
        </RouterLink>
        <RouterLink
          v-if="route.path === '/' || route.path === '/signin'"
          to="/signup"
          class="bg-[#470c0c] text-white px-3 py-2 rounded-xl whitespace-nowrap hover:bg-[#9e2028]"
        >
          Sign Up
        </RouterLink>
      </template>

      <template v-if="isAuthPage">
        <div class="relative">
          <button
            @click="toggleNotifs"
            class="relative p-2 rounded-lg text-white hover:bg-[#9e2028] cursor-pointer"
            aria-label="Notifications"
          >
            <svg
              xmlns="http://www.w3.org/2000/svg"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              class="h-6 w-6"
            >
              <path d="M6 8a6 6 0 0 1 12 0c0 7 3 9 3 9H3s3-2 3-9" />
              <path d="M10.3 21a1.94 1.94 0 0 0 3.4 0" />
            </svg>

            <span
              v-if="notificationStore.unreadCount > 0"
              class="absolute -top-1 -right-1 min-w-5 h-5 px-1 rounded-full bg-[#ffc457] text-black text-xs font-bold flex items-center justify-center"
            >
              {{ notificationStore.unreadCount > 9 ? '9+' : notificationStore.unreadCount }}
            </span>
          </button>

          <div v-if="showNotifs" class="fixed inset-0 z-30" @click="closeNotifs"></div>

          <div
            v-if="showNotifs"
            class="absolute right-0 top-full mt-2 w-72 z-40 rounded-xl bg-[#ffc457] border-transparent shadow-lg overflow-hidden"
          >
            <div class="flex justify-between items-center px-4 py-2 border-b-1 border-white">
              <span class="font-semibold">Notifications</span>
              <button
                v-if="notificationStore.notifications.length"
                @click="notificationStore.clearAll()"
                class="text-sm hover:text-red-700 cursor-pointer"
              >
                Clear all
              </button>
            </div>

            <ul class="max-h-80 overflow-y-auto">
              <li
                v-for="notif in notificationStore.notifications"
                :key="notif.id"
                class="flex justify-between items-start gap-2 px-4 py-3 border-b border-transparent/10"
                :class="{ 'bg-[#fcd895]': !notif.read }"
              >
                <div>
                  <p>{{ notif.message }}</p>
                  <p class="text-xs text-gray-700">{{ timeAgo(notif.time) }}</p>
                </div>
                <button
                  @click="notificationStore.removeNotification(notif.id)"
                  class="text-gray-700 hover:text-red-700 cursor-pointer"
                  aria-label="Remove notification"
                >
                  ✕
                </button>
              </li>

              <li
                v-if="notificationStore.notifications.length === 0"
                class="px-4 py-6 text-center text-sm"
              >
                No notifications yet.
              </li>
            </ul>
          </div>
        </div>

        <RouterLink to="/home" :class="navButton">Home</RouterLink>
        <button :class="navButton" @click="goToAccount">
          <span class="hidden lg:inline">View </span>Account
        </button>
        <button :class="navButton" @click="showConfirm = true">Logout</button>
      </template>
    </div>

    <div
      v-if="showConfirm"
      class="fixed inset-0 bg-black/40 flex justify-center items-center z-50"
      @click.self="showConfirm = false"
    >
      <div class="bg-transparent border-transparent rounded-xl p-6 text-center min-w-64">
        <p class="text-lg">Do you really want to log out?</p>
        <div class="flex justify-around mt-4">
          <button
            class="bg-[#7d1920] text-white px-4 py-1 rounded-lg hover:bg-[#9e2028] cursor-pointer"
            @click="signOut"
          >
            Confirm
          </button>
          <button
            class="bg-white px-4 py-1 rounded-lg hover:bg-gray-200 cursor-pointer"
            @click="showConfirm = false"
          >
            Cancel
          </button>
        </div>
      </div>
    </div>

    <div
      v-if="notificationStore.msgIsVisible"
      class="fixed top-25 right-10 z-20 max-w-xs px-4 py-2 rounded-md bg-red-300 text-lg text-green-900 shadow-md"
    >
      <p>{{ notificationStore.notifMsg }}</p>
    </div>
  </nav>
</template>
