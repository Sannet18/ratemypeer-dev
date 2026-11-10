<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useStore } from '../stores/store.js'


const router = useRouter();
const route = useRoute();
const store = useStore();
const formData = reactive({
    email: "",
    code: "",
})

const isFormFilled = computed(() => {
    return Object.values(formData).every(val => val.trim() !== '')
})

const handleVerify = async () => { 
    store.showSuccess("email successfully verified!")
    if (isFormFilled.value) {
        const success = await store.verifyEmail({...formData})
        if (success) {
            store.showSuccess("email successfully verified!")
            router.push('/signin')
        }
    }
}

</script>


<template>

<div class="flex justify-center h-155">

<div class="h-100 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Verify Your Email</h1><br>
    <form>

        <label for="email">Your Email Address: </label><br>
        <input v-model="formData.email" class="bg-white rounded-xl h-15 w-80 mt-2 px-4 py-2"><br>
        <label for="code">Check Your Email and Enter the Code: </label><br>
        <input v-model="formData.code" class="bg-white rounded-xl h-15 w-80 mt-2 px-4 py-2" maxLength="6"><br><br>


        <button @click.prevent="handleVerify" :disabled="!isFormFilled" class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Verify Email</button>

    </form>

    </div> 

</div>

</div>

</template>


<style scoped>


</style>