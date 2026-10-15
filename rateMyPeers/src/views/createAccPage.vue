<script setup>

import {ref, reactive, computed} from 'vue'
import { useRouter, useRoute } from 'vue-router'

const router = useRouter();
const route = useRoute();
const showPass = ref(false);
const formData = reactive({
    username: "",
    password: "",
    email: "",
    firstName: "",
    lastName: "",
})

</script>

<template>

<div class="flex justify-center items-center">

<div class="h-165 w-100 rounded-xl px-10 py-12 bg-[#ffc457] border-solid border-3 flex justify-center items-center">

    <div class="flex-row">

    <h1 class="text-2xl">Please Enter Your Creditionals</h1><br>
    <form>

        <label for="username">Username</label><br>
        <input v-model="formData.username" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="User123"><br><br>

        <label for="password">Password</label><br>
        <input v-model="formData.password" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="*************"><br><br>

        <label for="email">Email Address</label><br>
        <input v-model="formData.email" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="jdoe@eagles.bridgewater.edu"><br><br>
        
        <label for="firstName">First Name</label><br>
        <input v-model="formData.firstName" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="John"><br><br>
        
        <label for="lastName">Last Name</label><br>
        <input v-model="formData.lastName" class="bg-white rounded-xl h-8 w-60 mt-2 px-4 py-2" placeholder="Doe"><br><br>
        
        <button class="text-xl bg-[#ffb01c] rounded-xl px-4 py-2 hover:text-red-700">Create Account</button>

    </form>

    </div> 

</div>

</div>

</template>

<style scoped></style>
