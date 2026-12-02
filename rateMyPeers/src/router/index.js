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
import ModerationView from '@/views/ModerationView.vue'

// meta tags:
//   guest: true        -> only for logged OUT users (logged in users get sent to /home)
//   requiresAuth: true -> only for logged IN users (logged out users get sent to /signin)
//   modOnly: true      -> only for moderators (everyone else gets sent to /home)
//   no meta            -> anyone can open it (/verify is used both before and after logging in)
// moderators can use the whole site, plus /moderation (the "Moderation" button in the nav bar)
const routes = [
  { path: '/', name: 'landing', meta: { guest: true }, component: LandingView },
  { path: '/signin', name: 'login', meta: { guest: true }, component: SignIn },
  { path: '/signup', name: 'createAcc', meta: { guest: true }, component: CreateAccount },
  { path: '/verify', name: 'verifyEmail', component: VerifyEmail },

  { path: '/home', name: 'home', meta: { requiresAuth: true }, component: HomeView },
  { path: '/student', name: 'studentPage', component: StudentView },
  { path: '/review', name: 'reviewTicket', meta: { requiresAuth: true }, component: ReviewTicket },
  { path: '/report', name: 'reportTicket', meta: { requiresAuth: true }, component: ReportTicket },
  { path: '/account', name: 'account', meta: { requiresAuth: true }, component: ProfileView },

  {
    path: '/moderation',
    name: 'moderation',
    meta: { requiresAuth: true, modOnly: true },
    component: ModerationView,
  },

  { path: '/:pathMatch(.*)*', name: 'notFound', component: NotFoundView },
]

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
  scrollBehavior() {
    return { top: 0 }
  },
})

// runs before every page change to load the user and check if they are allowed to open the page
router.beforeEach((to) => {
  const userStore = useUserStore()

  // logged in = we have the user's details AND their login token
  const loggedIn = userStore.isAuth && !!getToken()

  // saved user but no token (e.g. token was cleared): treat as logged out
  if (userStore.isAuth && !getToken()) {
    userStore.signOut()
  }

  // not logged in and trying to open a members-only page -> sign in first
  if (to.meta.requiresAuth && !loggedIn) {
    return { path: '/signin', query: { redirect: to.fullPath } }
  }

  // regular users can't open the moderation page
  if (to.meta.modOnly && !userStore.isMod) {
    return '/home'
  }

  // already logged in and trying to open landing / sign in / sign up -> home
  if (to.meta.guest && loggedIn) {
    return '/home'
  }
  return true
})

export default router
