import { createRouter, createWebHistory } from 'vue-router'

import { useUserStore } from '@/stores/userStore'
import { getToken } from '../../util/auth'

import LandingView from '@/views/LandingView.vue'
import CreateAccount from '@/views/CreateAccount.vue'
import SignIn from '@/views/SignIn.vue'
import VerifyEmail from '@/views/VerifyEmail.vue'
import HomeView from '@/views/HomeView.vue'
import ProfileView from '@/views/ProfileView.vue'
import NotFoundView from '@/views/NotFoundView.vue'
import StudentView from '@/views/StudentView.vue'
import ReviewTicket from '@/views/ReviewTicket.vue'
import ReportTicket from '@/views/ReportTicket.vue'

// meta tags:
//   guest: true        -> only for logged OUT users (logged in users get sent to /home)
//   requiresAuth: true -> only for logged IN users (logged out users get sent to /signin)
//   no meta            -> anyone can open it (/verify is used both before and after logging in)
const routes = [
  { path: '/', name: 'landing', meta: { guest: true }, component: LandingView },
  { path: '/signin', name: 'login', meta: { guest: true }, component: SignIn },
  { path: '/signup', name: 'createAcc', meta: { guest: true }, component: CreateAccount },
  { path: '/verify', name: 'verifyEmail', component: VerifyEmail },

  { path: '/home', name: 'home', meta: { requiresAuth: true }, component: HomeView },
  { path: '/student', name: 'studentPage', meta: { requiresAuth: true }, component: StudentView },
  { path: '/review', name: 'reviewTicket', meta: { requiresAuth: true }, component: ReviewTicket },
  { path: '/report', name: 'reportTicket', meta: { requiresAuth: true }, component: ReportTicket },
  { path: '/account', name: 'account', meta: { requiresAuth: true }, component: ProfileView },

  { path: '/:pathMatch(.*)*', name: 'notFound', component: NotFoundView },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  // always start a new page at the top
  scrollBehavior() {
    return { top: 0 }
  },
})

// loads before every route change. can return a new route to redirect to, or true to let them through
router.beforeEach((to) => {
  const userStore = useUserStore()

  // logged in = we have the user's details AND their login token
  const loggedIn = userStore.isAuth && !!getToken()

  // saved user but no token (e.g. token was cleared): treat as logged out
  if (userStore.isAuth && !getToken()) {
    userStore.signOut()
  }

  // redirects ti signIn if not logged in and trying to access different routes(one that need auth)
  if (to.meta.requiresAuth && !loggedIn) {
    return { path: '/signin', query: { redirect: to.fullPath } }
  }

  // already logged in and trying to open landing / sign in / sign up -> home
  if (to.meta.guest && loggedIn) {
    return '/home'
  }

  // otherwise let them through
  return true
})

export default router
