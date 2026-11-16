<script setup>

import { ref, computed, reactive, onMounted } from 'vue'
import { useStore } from '../stores/store.js'
import Review from '../views/review.vue'

const store = useStore();

const selectedPhoto = ref(null)
const preview = ref(null)

const handlePfp = (event) => {
    const file = event.target.files[0]
    if (!file) return

    const allowed = ['image/png', 'image/jpeg', 'image/webp']
    const max = 5 * 1024 * 1024

    if (!allowed.includes(file.type)) {
        alert("Wrong photo format")
        event.target.value = ''
        return
    }

    if (file.size > max) {
        alert('File too big (max size 5 MB)')
        event.target.value = ''
        return
    }

    selectedPhoto.value = file
    preview.value = URL.createObjectURL(file)
}

const uploadPhoto = async () => {
    if (!selectedPhoto.value) return

    const success = await store.setPfp(selectedPhoto.value)
    if (success) {
        store.showSuccess()
        selectedPhoto.value = null
        preview.value = null
    }

}

const formData = reactive({
    firstName: "",
    lastName: "",
    username: "",
    email: "",
    currPass: ""
})

onMounted(async () => {
  const user = await store.getProfile()
  if (user) {
    formData.firstName = user.firstName || ""
    formData.lastName = user.lastName || ""
    formData.username = user.username || ""
    formData.email = user.email || ""

    await store.getReviews(user.id)
  }
})


const userVals = [
  { id: 1, text: 'Must be at least 5 characters', check: () => formData.firstName.trim().length >= 5 },
]

const firstNameVals = [
  { id: 2, text: 'Cannot be empty', check: () => formData.lastName.trim().length >= 1 },
]

const lastNameVals = [
  { id: 3, text: 'Cannot be empty', check: () => formData.lastName.trim().length >= 1 },
]

const userValsShown = computed(() => userVals.filter(r=>!r.check()))
const firstValsShown = computed(() => firstNameVals.filter(r=>!r.check()))
const lastValsShown = computed(() => lastNameVals.filter(r=>!r.check()))

const isFormValid = computed(() => userValsShown.value.length === 0 && firstValsShown.value.length === 0 && lastValsShown.value.length === 0)

const userExists = ref(false)

const handleModify= async () => { 
    if (!isFormValid.value) return

    const clean = {
        firstName: formData.firstName.trim(),
        lastName: formData.lastName.trim(),
        username: formData.username.trim(),
    }

    if (formData.email !== store.currUser?.email) {
        clean.email = formData.email.trim()
        clean.currPass = formData.currPass
    }

    const success = await store.modifyAcc(clean)
    if (success) {
        store.showSuccess()
        userExists.value = false
        formData.currPass = ""
    } else {
        userExists.value = true
    }
}


</script>

<template>

    <div class="h-155">

    <div v-if="store.currUser">

        <!--editable-->
        <div>
            <img :src="preview || store.currUser.profilePhotoUrl || '/circle.png'" class="h-30 mb-7 rounded-full">
            <input type="file" accept="image/png, image/jpeg, image/webp" @change="handlePfp" class="text-sm">
            <button v-if="selectedPhoto" @click.prevent="uploadPhoto" class="text-base bg-red-400 rounded-xl px-3 py-1 hover:text-white">Upload Photo</button>
        </div><br>

        <h1 class="text-4xl mb-5"><input type="text" class="w-60" v-model="formData.firstName" placeholder="First Name" <br>
        <input type="text" class="w-60" v-model="formData.lastName" placeholder="Last Name"></h1>

        <p class="text-lg"><input type="text" v-model="formData.username" placeholder="Username"></p>

        <p class="text-lg"><input type="email" v-model="formData.email" placeholder="Email"></p>

        <p v-if="formData.email !== store.currUser.email" class="text-lg mb-2"><input type="password" v-model="formData.currPass" placeholder="Current Password"></p>

        <p v-for="err in [...userValsShown, ...firstValsShown, ...lastValsShown]" :key="err.id" class="text-red-600 text-sm"> {{ err.text }} </p>

        <button class="text-xl bg-red-400 rounded-xl px-3 py-1 hover:text-white mt-5" @click.prevent="handleModify" :disabled="!isFormValid">Save Changes</button>

    </div>

    <div class="mt-5">
        <Review v-for="item in store.userReviews" :key="item.id" :review="item"></Review>

        <p v-if="store.userReviews.length === 0">No reviews have been left on your account yet.</p>

    </div>

</div>

</template>

<style scoped></style>