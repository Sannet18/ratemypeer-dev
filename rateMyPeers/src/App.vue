<script setup>

import { useRoute, useRouter } from 'vue-router';
import { useStore } from './stores/store.js'
import {ref, reactive, computed} from 'vue'

const store = useStore();
const route = useRoute();
const router = useRouter();

const formData = reactive({
  search: ""
})

const showSearch = ref(false)

async function handleSearch() {
  await store.findUser(formData.search)
  showSearch.value = true
}

async function selectStudent(student) {
  store.selectedStudent = student
  formData.search = ""
  store.searchResults = []
  showSearch.value = false
  await store.getReviews(student.id)
  router.push("/student")
}

</script>


<template>

<div class="app">


<nav class="bg-[#69151a] h-20 flex justify-between items-center">

  <div class="flex">
    <img src="../Bridgewater-College-BC-Mark.png" class="h-13 ml-5" alt="bridgewater college logo">
    <RouterLink to="/" v-if="store.currUser.value == null" class="text-white text-xl ml-5 mt-5">RateMyPeers</RouterLink>
    <RouterLink to="/home" v-if="store.currUser.value != null" class="text-white text-xl ml-5 mt-5">RateMyPeers</RouterLink>
  </div>

  <div>
    <form @submit.prevent="handleSearch">
      <input v-model="formData.search" @input="handleSearch" @focus="showSearch = true"type="search" placeholder="Jane Doe" class="text-black rounded-xl w-150 px-5 py-1 my-5 bg-white">
    </form>

    <ul v-if="showSearch && formData.search.trim() !== ''" class="absolute z-10">

      <li v-for="student in store.searchResults" :key="student.id" @click="selectStudent(student)" class="flex items-center gap-3 px-4 py-2 bg-red-400 hover:bg-red-300 rounded-md">
        <img :src="student.profilePhotoUrl || '/circle.png'" class="h-8 w-8 rounded-full">
        <div>
          <p class="text-xl">{{ student.firstName }} {{ student.lastName }}</p>
          <p class="text-lg">{{ student.username }}</p>
        </div>
      </li>

      <li v-if="store.searchResults.length === 0" class="px-4 py-3 text-xs text-black">No students found.</li>

    </ul>
  </div>

  <div class="links-right">
    <RouterLink v-if="['/', '/signup', '/verify'].includes(route.path)" class="text-black text-lg px-2 py-2 align-center rounded-lg mr-5 mt-10 mb-10 hover:text-white" to="/signin">Log In</RouterLink>
    <RouterLink v-if="['/', '/signin'].includes(route.path)" class="bg-[#470c0c] text-white text-md px-3 py-2 align-center rounded-xl mr-5 mt-10 mb-10 hover:bg-[#9e2028]" to="/signup">Sign Up</RouterLink>
    <RouterLink v-if="['/home', '/student', '/account', '/review', '/report'].includes(route.path)" class="bg-[#7d1920] text-white text-md px-3 py-2 align-center rounded-lg mr-5 mt-10 mb-10 hover:bg-[#9e2028]" to="/home">Home</RouterLink>
    <RouterLink v-if="['/home', '/student', '/account', '/review', '/report'].includes(route.path)" class="bg-[#7d1920] text-white text-md px-3 py-2 align-center rounded-lg mr-5 mt-10 mb-10 hover:bg-[#9e2028]" to="/account" @click="store.getProfile()">View Account</RouterLink>
    <RouterLink v-if="['/home', '/student', '/account', '/review', '/report'].includes(route.path)" class="bg-[#7d1920] text-white text-md px-3 py-2 align-center rounded-lg mr-5 mt-10 mb-10 hover:bg-[#9e2028]" to="/" @click="store.signOut()">Logout</RouterLink>
  </div>

</nav>

<img class="mt-20 absolute h-full w-full z-[-1]" src="/ernie.jpeg">

<main class="bg-[#fcd895] opacity-90 w-full p-20">
  <RouterView></RouterView>

  <div v-if="store.msgIsVisible" class="absolute p-2 z-2 top-25 right-10 rounded-md bg-red-300 h-12 w-40 flex justify-center text-2xl text-green-900">
    <p>{{store.notifMsg}}</p>
  </div>

</main>

</div>

</template>


<style scoped>

html, body, * {
  font-family: "Saira", sans-serif;
}

.app {
  height: 100vh;
  width: 100vw;
  justify-self: center;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  position: relative;
  max-height: 100%;
}

.links-right {
    display: flex;
    justify-content: flex-end;
}

</style>
