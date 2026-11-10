<script setup>

import { ref, computed, reactive } from 'vue'
import { useStore } from '../stores/store.js'

const store = useStore();

const formData = reactive({
    username: "",
    firstName: "",
    lastName: "",
    email: "",
    currPass: ""
})


const userVals = [
  { id: 1, text: 'Must be at least 5 characters', check: () => formData.firstName.length >= 5 },
]

const firstNameVals = [
  { id: 2, text: 'Cannot be empty', check: () => formData.lastName.length >= 1 },
]

const lastNameVals = [
  { id: 3, text: 'Cannot be empty', check: () => formData.lastName.length >= 1 },
]

const userValsShown = computed(() => userVals.filter(r=>!r.check()))
const firstValsShown = computed(() => firstNameVals.filter(r=>!r.check()))
const lastValsShown = computed(() => lastNameVals.filter(r=>!r.check()))

const isFormValid = computed(() => userValsShown.value.length === 0 && firstValsShown.value.length === 0 && lastValsShown.value.length === 0)

const userExists = ref(false)

const handleModify= async () => { 
    if (isFormValid.value) {
        const success = await store.modifyAcc({...formData})
    if (success) {
        store.showSuccess()
        userExists.value = false;
    } else {
        userExists.value = true;
    }
  }
}

const allReviewsVisible = ref(false)

function toggleReviewsVisible() {
    if (allReviewsVisible) {

    } else {

    }
    allReviewsVisible.value = !allReviewsVisible.value
}


</script>

<template>

    <div>

        <!--editable-->
        <img src="/circle.png" class="h-30 mb-7">
        <h1 class="text-4xl mb-5"><input type="text" class="w-60" v-model="formData.firstName" value={{ store.currUser.value.firstName }}> <br>
        <input type="text" class="w-60" v-model="formData.lastName" value={{ store.currUser.value.lastName }}></h1>
        <p class="text-lg"><input type="text" v-model="formData.username" value={{ store.currUser.value.username }}></p>
        <p class="text-lg"><input type="text" v-model="formData.email" value={{ store.currUser.value.email }}></p>
        <p class="text-lg"><input type="password" v-model="formData.currPass" value={{ store.currUser.value.password }}></p>

        <button class="text-xl bg-red-400 rounded-xl px-3 py-1 hover:text-white mt-5" @click.prevent="handleModify" :disabled="!isFormValid">Update Changes</button>


    </div>

    <div class="mt-5">
        <!--v-for for however many reviews a user has, populate each instance using the data-->
        <RouterView name="review"></RouterView>
        <RouterView name="review"></RouterView>
        <RouterView name="review"></RouterView>
        
        <br>
        <button class="text-xl rounded-xl bg-red-400 px-3 py-1 hover:text-white" @click.prevent="toggleReviewsVisible" v-if="!allReviewsVisible">See More</button>
        <button class="text-xl rounded-xl bg-red-400 px-3 py-1 hover:text-white" @click.prevent="toggleReviewsVisible" v-if="allReviewsVisible">See Less</button>

    </div>


</template>

<style scoped></style>