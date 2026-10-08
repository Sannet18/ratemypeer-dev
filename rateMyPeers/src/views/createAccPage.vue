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
    name: "",
})

</script>

<template>



<h1>Please Enter Your Creditionals</h1>
<form>

    <label for="username">Username</label><br>
    <input v-model="formData.username" class="border-dashed border-2"><br>

    <label for="password">Password</label><br>
    <input v-model="formData.password" class="border-dashed border-2"><br>
    
    <label for="password">Email</label><br>
    <input v-model="formData.email" class="border-dashed border-2"><br>
    
    <label for="password">name</label><br>
    <input v-model="formData.name" class="border-dashed border-2"><br><br>

    <button class="border-dashed border-2">Create Account</button>

</form>

</template>

<style scoped></style>
