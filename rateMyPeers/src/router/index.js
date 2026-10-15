import { createRouter, createWebHistory } from 'vue-router'

import Landing from '../views/landingPage.vue'
import CreateAcc from '../views/createAccPage.vue'
import Login from '../views/loginPage.vue'
import Home from '../views/homePage.vue'
import ViewAcc from '../views/viewAccPage.vue'
import NotFound from '../views/notFoundPage.vue'


const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: '/', name: "landing", component: Landing },
    { path: '/signin', name: "login", component: Login },
    { path: '/signup', name: "createAcc", component: CreateAcc },
    { path: '/home', name: "home", component: Home },
    { path: '/account', name: "account", component: ViewAcc },
    { path: '/:pathMatch(.*)*', name: "notFound", component: NotFound },
  ],
})

export default router
