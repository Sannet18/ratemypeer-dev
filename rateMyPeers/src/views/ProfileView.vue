<script setup>
import NavBar from './NavBar.vue'

import { ref, reactive, computed, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import { useReviewStore } from '@/stores/reviewStore'
import { useNotificationStore } from '@/stores/notificationStore'
import Review from '@/components/Review.vue'

const userStore = useUserStore()
const reviewStore = useReviewStore()
const notificationStore = useNotificationStore()

const user = computed(() => userStore.currUser)

// edit popup
const showEdit = ref(false)

function openEdit() {
  fillForm()
  apiError.value = ''
  showEdit.value = true
}

function closeEdit() {
  showEdit.value = false
}

// for pfps, the backend has no photo upload endpoint yet (no /api/profile-photo route),
// so the "Change" photo button is hidden. just change to true once it exists.
const PHOTO_UPLOAD_ENABLED = false

const ALLOWED_TYPES = ['image/png', 'image/jpeg', 'image/webp']
const MAX_SIZE = 5 * 1024 * 1024 // 5 MB

const selectedPhoto = ref(null) // file picked but not uploaded yet
const preview = ref(null) // temporary url to show the picked photo
const photoError = ref('')
const isUploading = ref(false)

// runs when a file is picked; checks it before showing a preview
function handlePfp(event) {
  const file = event.target.files[0]
  event.target.value = '' // lets the same file be picked again later
  if (!file) return

  photoError.value = ''

  if (!ALLOWED_TYPES.includes(file.type)) {
    photoError.value = 'Please use a PNG, JPG or WEBP image.'
    return
  }
  if (file.size > MAX_SIZE) {
    photoError.value = 'Image is too big (max 5 MB).'
    return
  }

  selectedPhoto.value = file
  preview.value = URL.createObjectURL(file)
}

function cancelPhoto() {
  if (preview.value) URL.revokeObjectURL(preview.value) // free the temporary url
  selectedPhoto.value = null
  preview.value = null
}

async function uploadPhoto() {
  if (!selectedPhoto.value) return
  isUploading.value = true

  const success = await userStore.setPfp(selectedPhoto.value)
  isUploading.value = false

  if (success) {
    notificationStore.showSuccess('Photo updated!')
    cancelPhoto()
  } else {
    photoError.value = userStore.errorState || 'Could not upload the photo.'
  }
}

/* ---------------- edit form ---------------- */

const formData = reactive({
  firstName: '',
  lastName: '',
  username: '',
  email: '',
  currPass: '',
})

// copy the saved account details into the form
function fillForm() {
  formData.firstName = user.value?.firstName || ''
  formData.lastName = user.value?.lastName || ''
  formData.username = user.value?.username || ''
  formData.email = user.value?.email || ''
  formData.currPass = ''
}

onMounted(async () => {
  const profile = await userStore.getProfile()
  if (profile) {
    fillForm()
    await reviewStore.getReviews(profile.id)
  }
})

// changing the email needs the current password
const emailChanged = computed(() => formData.email.trim() !== (user.value?.email || ''))

// same rules as CreateAccount; each one turns green when it passes
const rules = computed(() => ({
  firstName: [{ text: 'Cannot be empty', ok: formData.firstName.trim() !== '' }],
  lastName: [{ text: 'Cannot be empty', ok: formData.lastName.trim() !== '' }],
  username: [
    { text: 'At least 5 characters', ok: formData.username.trim().length >= 5 },
    {
      text: 'Starts with a letter',
      ok: /^[A-Za-z]/.test(formData.username.trim()),
    },
    {
      text: 'Only letters and numbers',
      ok: /^[A-Za-z0-9]*$/.test(formData.username.trim()),
    },
  ],
  email: [
    {
      text: 'Must be an @eagles.bridgewater.edu address',
      ok: /^[^\s@]+@eagles\.bridgewater\.edu$/.test(formData.email.trim()),
    },
  ],
  currPass: emailChanged.value
    ? [{ text: 'Needed to change your email', ok: formData.currPass !== '' }]
    : [],
}))

// true when a field has a rule that isn't met
const hasError = (field) => rules.value[field].some((r) => !r.ok)

const isFormValid = computed(() => Object.keys(rules.value).every((field) => !hasError(field)))

// only allow saving if something actually changed
const isChanged = computed(
  () =>
    formData.firstName.trim() !== (user.value?.firstName || '') ||
    formData.lastName.trim() !== (user.value?.lastName || '') ||
    formData.username.trim() !== (user.value?.username || '') ||
    emailChanged.value,
)

const apiError = ref('')
const isSaving = ref(false)

async function handleModify() {
  if (!isFormValid.value || !isChanged.value) return

  apiError.value = ''
  isSaving.value = true

  const clean = {
    firstName: formData.firstName.trim(),
    lastName: formData.lastName.trim(),
    username: formData.username.trim(),
  }
  if (emailChanged.value) {
    clean.email = formData.email.trim()
    clean.currentPassword = formData.currPass
  }

  // remember this before fillForm() resets the form
  const changedEmail = emailChanged.value

  const success = await userStore.modifyAcc(clean)
  isSaving.value = false

  if (success) {
    // the server marks a new email as unverified and sends it a code;
    // the banner at the top of the page shows up because user.emailVerified is now false
    notificationStore.showSuccess(
      changedEmail ? 'Account updated! Check your new email for a code.' : 'Account updated!',
    )
    fillForm()
    showEdit.value = false // close the popup
  } else {
    apiError.value = userStore.errorState || 'Could not save your changes.'
  }
}

/* ---------------- email verification ---------------- */

// the server sends emailVerified: false after the email is changed.
// until it's verified, the user can't sign in again (login returns 403 "Email not verified.")
const needsVerify = computed(() => user.value?.emailVerified === false)
const isResending = ref(false)

async function resendCode() {
  isResending.value = true
  const success = await userStore.resendVerification(user.value.email)
  isResending.value = false

  if (success) {
    notificationStore.showSuccess('New code sent!')
  } else {
    notificationStore.addNotification(userStore.errorState || 'Could not send a new code.')
  }
}

// Review stats (for the "Reviews About You" section)
const reviewCount = computed(() => reviewStore.userReviews.length)

// average of all ratings, to 1 decimal place (null if no reviews)
const avgRating = computed(() => {
  if (!reviewCount.value) return null
  const total = reviewStore.userReviews.reduce((sum, r) => sum + (Number(r.rating) || 0), 0)
  return (total / reviewCount.value).toFixed(1)
})
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full flex-1 px-5 py-10 lg:px-20">
    <div v-if="user" class="max-w-4xl mx-auto">
      <!-- tells user to verify their email after changing it -->
      <div
        v-if="needsVerify"
        class="mb-6 rounded-xl bg-white/80 border-l-8 border-l-[#7d1920] px-6 py-4 flex flex-col sm:flex-row sm:items-center gap-3"
      >
        <p class="flex-1">
          <strong>Verify your email.</strong> We sent a code to {{ user.email }}. You won't be able
          to sign in again until it's verified.
        </p>
        <div class="flex gap-2 shrink-0">
          <!-- sends the email along so the verify page can fill it in -->
          <RouterLink
            :to="{ path: '/verify', query: { email: user.email } }"
            class="bg-[#7d1920] text-white rounded-lg px-3 py-1.5 hover:bg-[#9e2028]"
          >
            Enter Code
          </RouterLink>
          <button
            @click="resendCode"
            :disabled="isResending"
            class="bg-white rounded-lg px-3 py-1.5 hover:bg-gray-200 cursor-pointer disabled:opacity-50"
          >
            {{ isResending ? 'Sending...' : 'Resend Code' }}
          </button>
        </div>
      </div>

      <!-- profile header -->
      <section
        class="rounded-xl bg-[#ffc457] border-transparent border-3 px-8 py-6 flex flex-col sm:flex-row items-center gap-6 shadow-lg"
      >
        <!-- photo: hovering shows "Change", clicking opens the file picker -->
        <div class="text-center shrink-0">
          <!-- photo backend hasnt been implemented yet so I disabled it -->
          <img
            v-if="!PHOTO_UPLOAD_ENABLED"
            :src="user.profilePhotoUrl || '/circle.png'"
            class="h-28 w-28 rounded-full object-cover border-4 border-white"
            alt="profile photo"
          />

          <label v-else class="relative inline-block cursor-pointer group" title="Change photo">
            <img
              :src="preview || user.profilePhotoUrl || '/circle.png'"
              class="h-28 w-28 rounded-full object-cover border-4 border-white"
              alt="profile photo"
            />
            <span
              class="absolute inset-0 rounded-full bg-black/50 text-white text-sm flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity"
              >Change</span
            >
            <input
              type="file"
              accept="image/png, image/jpeg, image/webp"
              class="hidden"
              @change="handlePfp"
            />
          </label>

          <!-- save / cancel only show after picking a new photo -->
          <div v-if="selectedPhoto" class="flex justify-center gap-2 mt-2">
            <button
              @click="uploadPhoto"
              :disabled="isUploading"
              class="bg-[#7d1920] text-white text-xs rounded-lg px-2 py-1 hover:bg-[#9e2028] cursor-pointer disabled:opacity-50"
            >
              {{ isUploading ? 'Uploading...' : 'Save' }}
            </button>
            <button
              @click="cancelPhoto"
              class="bg-white text-xs rounded-lg px-2 py-1 hover:bg-gray-200 cursor-pointer"
            >
              Cancel
            </button>
          </div>
          <p v-if="photoError" class="text-red-800 text-xs mt-1 max-w-40">
            {{ photoError }}
          </p>
        </div>

        <!-- name + details -->
        <div class="flex-1 text-center sm:text-left">
          <h1 class="text-3xl">{{ user.firstName }} {{ user.lastName }}</h1>
          <p class="text-gray-700">@{{ user.username }} · {{ user.email }}</p>
          <button
            @click="openEdit"
            class="mt-3 bg-[#7d1920] text-white rounded-lg px-4 py-1.5 hover:bg-[#9e2028] cursor-pointer"
          >
            ✎ Edit Profile
          </button>
        </div>

        <!-- your stats -->
        <div class="flex gap-4 shrink-0">
          <div class="bg-white/70 rounded-lg px-5 py-2 text-center">
            <p class="text-2xl font-bold text-[#7d1920]">
              {{ avgRating ?? '–' }}<span class="text-base">★</span>
            </p>
            <p class="text-xs">Avg Rating</p>
          </div>
          <div class="bg-white/70 rounded-lg px-5 py-2 text-center">
            <p class="text-2xl font-bold text-[#7d1920]">{{ reviewCount }}</p>
            <p class="text-xs">Reviews</p>
          </div>
        </div>
      </section>
      <!-- the reviews -->
      <section class="mt-8">
        <h2 class="text-2xl">Reviews About You</h2>
        <Review v-for="item in reviewStore.userReviews" :key="item.id" :review="item" />
        <p v-if="reviewCount === 0" class="mt-4 rounded-xl bg-white/50 px-6 py-8 text-center">
          No reviews have been left on your account yet.
        </p>
      </section>
    </div>
  </main>

  <div
    v-if="showEdit"
    class="fixed inset-0 z-50 bg-black/40 flex justify-center items-center p-5"
    @click.self="closeEdit"
  >
    <div
      class="w-110 max-h-full overflow-y-auto rounded-xl bg-[#ffc457] border-transparent border-3 px-8 py-6"
    >
      <h2 class="text-2xl mb-4">Edit Profile</h2>
      <form @submit.prevent="handleModify" class="flex flex-col gap-3">
        <div class="flex gap-3">
          <div class="flex-1 min-w-0">
            <label for="firstNameInput">First Name</label>
            <input
              id="firstNameInput"
              v-model="formData.firstName"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
            />
            <ul v-if="hasError('firstName')" class="rules">
              <li v-for="r in rules.firstName" :key="r.text" :class="{ valid: r.ok }">
                {{ r.text }}
              </li>
            </ul>
          </div>
          <div class="flex-1 min-w-0">
            <label for="lastNameInput">Last Name</label>
            <input
              id="lastNameInput"
              v-model="formData.lastName"
              class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
            />
            <ul v-if="hasError('lastName')" class="rules">
              <li v-for="r in rules.lastName" :key="r.text" :class="{ valid: r.ok }">
                {{ r.text }}
              </li>
            </ul>
          </div>
        </div>

        <div>
          <label for="usernameInput">Username</label>
          <input
            id="usernameInput"
            v-model="formData.username"
            class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
          />
          <ul v-if="hasError('username')" class="rules">
            <li v-for="r in rules.username" :key="r.text" :class="{ valid: r.ok }">
              {{ r.text }}
            </li>
          </ul>
        </div>

        <div>
          <label for="emailInput">Email</label>
          <input
            id="emailInput"
            type="email"
            v-model="formData.email"
            class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
          />
          <ul v-if="hasError('email')" class="rules">
            <li v-for="r in rules.email" :key="r.text" :class="{ valid: r.ok }">
              {{ r.text }}
            </li>
          </ul>
        </div>

        <!-- only shows when the email was changed -->
        <div v-if="emailChanged">
          <label for="currPassInput">Current Password</label>
          <input
            id="currPassInput"
            type="password"
            v-model="formData.currPass"
            class="field focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
          />
          <ul v-if="hasError('currPass')" class="rules">
            <li v-for="r in rules.currPass" :key="r.text" :class="{ valid: r.ok }">
              {{ r.text }}
            </li>
          </ul>
          <!-- I have to check the terminal and give a new code here -->
          <p class="text-xs mt-2">
            We'll send a code to your new email. You'll need to verify it before you can sign in
            again.
          </p>
        </div>

        <span v-if="apiError" class="text-red-800 text-xs">{{ apiError }}</span>
        <div class="flex gap-3 mt-2">
          <button
            type="submit"
            :disabled="!isFormValid || !isChanged || isSaving"
            class="flex-1 text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700 cursor-pointer disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:text-black"
          >
            {{ isSaving ? 'Saving...' : 'Save Changes' }}
          </button>
          <button
            type="button"
            @click="closeEdit"
            class="bg-white rounded-xl px-4 py-2 hover:bg-gray-200 cursor-pointer"
          >
            Cancel
          </button>
        </div>
      </form>
    </div>
  </div>
</template>

<style scoped>
.field {
  display: block;
  box-sizing: border-box;
  width: 100%;
  margin-top: 4px;
  padding: 6px 14px;
  border-radius: 12px;
  background-color: white;
}

.rules {
  list-style: disc;
  padding-left: 18px;
  margin-top: 4px;
  font-size: 0.75rem;
  color: #991b1b;
}

.valid {
  color: green;
}
</style>
