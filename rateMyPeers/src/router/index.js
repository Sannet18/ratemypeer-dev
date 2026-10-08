import { createRouter, createWebHistory } from 'vue-router'

import Landing from '../views/landingPage.vue'
import CreateAcc from '../views/createAccPage.vue'
import Login from '../views/loginPage.vue'
import Home from '../views/homePage.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: "landing", component: Landing },
    { path: '/signin', name: "login", component: Login },
    { path: '/signup', name: "createAcc", component: CreateAcc },
    { path: '/home', name: "home", component: Home },
  ],
})

export default router
