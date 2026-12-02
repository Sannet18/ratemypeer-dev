<script setup>
import NavBar from './NavBar.vue'

import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useUserStore } from '@/stores/userStore'
import { useReportStore } from '@/stores/reportStore'
import { useNotificationStore } from '@/stores/notificationStore'

const userStore = useUserStore()
const reportStore = useReportStore()
const notificationStore = useNotificationStore()

const tab = ref('reports') // 'reports' or 'appeals'

// list for reports
const filters = reactive({
  status: 'pending',
  type: '',
})

const statusOptions = [
  { value: 'pending', label: 'pending' },
  { value: 'confirmed', label: 'confirmed' },
  { value: 'denied', label: 'denied' },
  { value: '', label: 'All' },
]

const typeOptions = [
  { value: '', label: 'All types' },
  { value: 'review', label: 'Reviews' },
  { value: 'account', label: 'Accounts' },
]

function loadReports() {
  reportStore.getReports({ status: filters.status, type: filters.type })
}

// reload whenever a filter changes
watch(filters, loadReports)

const showDetails = ref(false)
const reasoning = ref('')
const actionError = ref('')
const isActing = ref(false)

const report = computed(() => reportStore.selectedReport)

// who would be banned: the review's author, or the reported account
const userToBan = computed(() => {
  if (!report.value) return null
  return report.value.targetType === 'review'
    ? report.value.review?.reviewerId
    : report.value.targetId
})

async function openReport(item) {
  reasoning.value = ''
  actionError.value = ''
  showDetails.value = true
  await reportStore.getReportDetails(item.id)
  if (!reportStore.selectedReport) actionError.value = reportStore.errorState
}

function closeReport() {
  showDetails.value = false
}

// runs confirm / deny / ban and shows the result
async function act(kind) {
  if (!reasoning.value.trim()) {
    actionError.value = 'Please write a reasoning first.'
    return
  }

  actionError.value = ''
  isActing.value = true
  let success = false

  if (kind === 'confirm') {
    success = await reportStore.confirmReport(report.value.id, reasoning.value.trim())
  } else if (kind === 'deny') {
    success = await reportStore.denyReport(report.value.id, reasoning.value.trim())
  } else if (kind === 'ban') {
    success = !!(await reportStore.banUser(userToBan.value, reasoning.value.trim()))
  }

  isActing.value = false

  if (!success) {
    actionError.value = reportStore.errorState
    return
  }

  const messages = {
    confirm: `Report #${report.value.id} confirmed.`,
    deny: `Report #${report.value.id} denied.`,
    ban: `User #${userToBan.value} banned.`,
  }
  notificationStore.showSuccess(messages[kind])

  // confirm/deny finish the report, so close and refresh the list
  if (kind !== 'ban') {
    closeReport()
    loadReports()
  }
}

// the appeals
const appealStatus = ref('pending')
const appealReasoning = reactive({}) // reasoning typed for each appeal, by id
const appealError = reactive({})

watch(appealStatus, (status) => reportStore.getAppeals(status))

// load a tab's list when it's opened
watch(tab, (t) => {
  if (t === 'appeals') reportStore.getAppeals(appealStatus.value)
  if (t === 'users') loadUsers()
})

async function decide(appeal, decision) {
  const text = (appealReasoning[appeal.id] || '').trim()
  if (!text) {
    appealError[appeal.id] = 'Please write a reasoning first.'
    return
  }

  appealError[appeal.id] = ''
  const success = await reportStore.decideAppeal(appeal.id, decision, text)

  if (success) {
    notificationStore.showSuccess(`Appeal ${decision === 'approve' ? 'approved' : 'rejected'}.`)
  } else {
    appealError[appeal.id] = reportStore.errorState
  }
}

// to ban or unban
const userFilter = reactive({
  status: 'all', // 'all', 'active' or 'banned'
  search: '',
})

const userStatusOptions = [
  { value: 'all', label: 'All' },
  { value: 'active', label: 'Active' },
  { value: 'banned', label: 'Banned' },
]

function loadUsers() {
  reportStore.getUsers({ status: userFilter.status, search: userFilter.search })
}

watch(() => userFilter.status, loadUsers)

// reload while typing in the search, but wait until they stop for 300ms
let searchTimer = null
watch(
  () => userFilter.search,
  () => {
    clearTimeout(searchTimer)
    searchTimer = setTimeout(loadUsers, 300)
  },
)

const banOpenFor = ref(null) // id of the user whose ban form is open
const banReason = reactive({}) // ban reason typed for each user, by id
const userError = reactive({}) // error shown under each user, by id
const busyUser = ref(null) // id of the user being banned/unbanned right now

// moderators can't be banned (the server blocks it), and neither can you
const canBan = (u) => u.role !== 'moderator' && u.id !== String(userStore.currUser?.id)

function openBan(u) {
  banOpenFor.value = u.id
  banReason[u.id] = ''
  userError[u.id] = ''
}

async function confirmBan(u) {
  const reason = (banReason[u.id] || '').trim()
  if (!reason) {
    userError[u.id] = 'Please write a reason for the ban.'
    return
  }

  busyUser.value = u.id
  const result = await reportStore.banUser(u.id, reason)
  busyUser.value = null

  if (result) {
    banOpenFor.value = null
    notificationStore.showSuccess(`${u.firstName} ${u.lastName} banned.`)
  } else {
    userError[u.id] = reportStore.errorState
  }
}

async function unban(u) {
  userError[u.id] = ''
  busyUser.value = u.id
  const result = await reportStore.unbanUser(u.id)
  busyUser.value = null

  if (result) {
    notificationStore.showSuccess(`${u.firstName} ${u.lastName} unbanned.`)
  } else {
    userError[u.id] = reportStore.errorState
  }
}

function formatDate(value) {
  if (!value) return ''
  return new Date(value).toLocaleString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
    hour: 'numeric',
    minute: '2-digit',
  })
}

// badge colors for each status
const statusColor = {
  pending: 'bg-yellow-200',
  confirmed: 'bg-green-300',
  denied: 'bg-gray-300',
  approved: 'bg-green-300',
  rejected: 'bg-gray-300',
  active: 'bg-green-300',
  banned: 'bg-red-300',
}

onMounted(loadReports)
</script>

<template>
  <NavBar />
  <main class="bg-[#fcd895] opacity-90 w-full flex-1 px-5 py-10 lg:px-20 ">
    <div class="max-w-5xl mx-auto">
      <h1 class="text-3xl">Moderation</h1>
      <p class="text-gray-700 mb-6">Signed in as {{ userStore.currUser?.username }} (moderator)</p>

      <!-- tabs -->
      <div class="flex gap-2 border-b-3 border-[#7d1920]">
        <button
          v-for="t in [
            { id: 'reports', label: 'Reports' },
            { id: 'appeals', label: 'Appeals' },
            { id: 'users', label: 'Users' },
          ]"
          :key="t.id"
          @click="tab = t.id"
          class="px-5 py-2 rounded-t-lg cursor-pointer"
          :class="tab === t.id ? 'bg-[#7d1920] text-white' : 'hover:bg-white/60'"
        >
          {{ t.label }}
        </button>
      </div>

      <!-- Reports tab -->
      <section v-if="tab === 'reports'">
        <!-- filters -->
        <div class="flex flex-wrap items-center gap-2 mt-5">
          <button
            v-for="opt in statusOptions"
            :key="opt.label"
            @click="filters.status = opt.value"
            class="rounded-full px-3 py-1 text-sm border-2 border-[#7d1920] cursor-pointer capitalize"
            :class="
              filters.status === opt.value
                ? 'bg-[#7d1920] text-white'
                : 'bg-white/70 text-[#7d1920] hover:bg-white'
            "
          >
            {{ opt.label }}
          </button>

          <select v-model="filters.type" class="ml-auto bg-white rounded-lg px-3 py-1">
            <option v-for="opt in typeOptions" :key="opt.label" :value="opt.value">
              {{ opt.label }}
            </option>
          </select>
        </div>

        <p v-if="reportStore.isLoading" class="mt-6 text-center">Loading...</p>
        <p
          v-else-if="reportStore.errorState && !reportStore.reports.length"
          class="mt-6 text-center text-red-800"
        >
          {{ reportStore.errorState }}
        </p>

        <!-- report list -->
        <template v-else>
          <article
            v-for="item in reportStore.reports"
            :key="item.id"
            class="mt-4 rounded-xl bg-[#ffc457] px-6 py-4 shadow-sm flex flex-col sm:flex-row sm:items-center gap-3"
          >
            <div class="flex-1 min-w-0">
              <div class="flex flex-wrap items-center gap-2 text-sm">
                <span class="font-bold">#{{ item.id }}</span>
                <span class="rounded-full px-2 py-0.5 bg-white/70">
                  {{ item.targetType === 'review' ? 'Review' : 'Account' }} #{{ item.targetId }}
                </span>
                <span class="rounded-full px-2 py-0.5" :class="statusColor[item.status]">
                  {{ item.status }}
                </span>
                <span v-if="item.appealUsed" class="rounded-full px-2 py-0.5 bg-white/70"
                  >appealed</span
                >
                <span class="text-gray-700">{{ formatDate(item.createdAt) }}</span>
              </div>
              <p class="mt-2 truncate">"{{ item.reason }}"</p>
            </div>

            <button
              @click="openReport(item)"
              class="shrink-0 bg-[#7d1920] text-white rounded-lg px-4 py-1.5 hover:bg-[#9e2028] cursor-pointer"
            >
              {{ item.status === 'pending' ? 'Review' : 'View' }}
            </button>
          </article>

          <p
            v-if="reportStore.reports.length === 0"
            class="mt-4 rounded-xl bg-white/50 px-6 py-8 text-center"
          >
            No reports here. 🎉
          </p>
        </template>
      </section>

      <!-- Appeals tab -->
      <section v-else-if="tab === 'appeals'">
        <div class="flex flex-wrap gap-2 mt-5">
          <button
            v-for="s in ['Pending', 'Approved', 'Rejected']"
            :key="s"
            @click="appealStatus = s"
            class="rounded-full px-3 py-1 text-sm border-2 border-[#7d1920] cursor-pointer capitalize"
            :class="
              appealStatus === s
                ? 'bg-[#7d1920] text-white'
                : 'bg-white/70 text-[#7d1920] hover:bg-white'
            "
          >
            {{ s }}
          </button>
        </div>

        <p v-if="reportStore.isLoading" class="mt-6 text-center">Loading...</p>

        <template v-else>
          <article
            v-for="appeal in reportStore.appeals"
            :key="appeal.id"
            class="mt-4 rounded-xl bg-[#ffc457] px-6 py-4 shadow-sm"
          >
            <div class="flex flex-wrap items-center gap-2 text-sm">
              <span class="font-bold">Appeal #{{ appeal.id }}</span>
              <span class="rounded-full px-2 py-0.5 bg-white/70"
                >Report #{{ appeal.reportId }}</span
              >
              <span class="rounded-full px-2 py-0.5 bg-white/70"
                >User #{{ appeal.appellantId }}</span
              >
              <span class="rounded-full px-2 py-0.5" :class="statusColor[appeal.status]">
                {{ appeal.status }}
              </span>
              <span class="text-gray-700">{{ formatDate(appeal.createdAt) }}</span>
            </div>

            <p class="mt-2">"{{ appeal.message }}"</p>

            <!-- already decided: show the decision -->
            <p v-if="appeal.status !== 'pending'" class="mt-2 text-sm text-gray-700">
              Decision: {{ appeal.decisionReasoning }}
            </p>

            <!-- pending: write a reasoning, then approve or reject -->
            <div v-else class="mt-3 flex flex-col sm:flex-row gap-2">
              <input
                v-model="appealReasoning[appeal.id]"
                @input="appealError[appeal.id] = ''"
                class="field flex-1 !mt-0 focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
                placeholder="Reasoning for your decision"
              />
              <button
                @click="decide(appeal, 'approve')"
                class="bg-[#7d1920] text-white rounded-lg px-4 py-1.5 hover:bg-[#9e2028] cursor-pointer"
              >
                Approve
              </button>
              <button
                @click="decide(appeal, 'reject')"
                class="bg-white rounded-lg px-4 py-1.5 hover:bg-gray-200 cursor-pointer"
              >
                Reject
              </button>
            </div>
            <p v-if="appealError[appeal.id]" class="text-red-800 text-xs mt-1">
              {{ appealError[appeal.id] }}
            </p>
          </article>

          <p
            v-if="reportStore.appeals.length === 0"
            class="mt-4 rounded-xl bg-white/50 px-6 py-8 text-center"
          >
            {{ reportStore.errorState || 'No appeals here.' }}
          </p>
        </template>
      </section>

      <!-- User tab -->
      <section v-else>
        <!-- filters + search -->
        <div class="flex flex-wrap items-center gap-2 mt-5">
          <button
            v-for="opt in userStatusOptions"
            :key="opt.value"
            @click="userFilter.status = opt.value"
            class="rounded-full px-3 py-1 text-sm border-2 border-[#7d1920] cursor-pointer"
            :class="
              userFilter.status === opt.value
                ? 'bg-[#7d1920] text-white'
                : 'bg-white/70 text-[#7d1920] hover:bg-white'
            "
          >
            {{ opt.label }}
          </button>

          <input
            v-model="userFilter.search"
            type="search"
            placeholder="Search name, username or email"
            class="ml-auto bg-white rounded-lg px-3 py-1 w-full sm:w-72 focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
          />
        </div>

        <p
          v-if="!reportStore.isLoading && reportStore.usersCount > reportStore.users.length"
          class="mt-3 text-sm text-gray-700"
        >
          Showing {{ reportStore.users.length }} of {{ reportStore.usersCount }}. Search to narrow
          it down.
        </p>

        <p v-if="reportStore.isLoading" class="mt-6 text-center">Loading...</p>

        <template v-else>
          <article
            v-for="u in reportStore.users"
            :key="u.id"
            class="mt-4 rounded-xl bg-[#ffc457] px-6 py-4 shadow-sm"
          >
            <div class="flex flex-col sm:flex-row sm:items-center gap-3">
              <!-- name, username, badges -->
              <div class="flex-1 min-w-0">
                <p class="text-lg">
                  {{ u.firstName }} {{ u.lastName }}
                  <span class="text-sm text-gray-700">@{{ u.username }}</span>
                </p>
                <div class="flex flex-wrap items-center gap-2 text-sm mt-1">
                  <span class="rounded-full px-2 py-0.5" :class="statusColor[u.status]">
                    {{ u.status }}
                  </span>
                  <span
                    class="rounded-full px-2 py-0.5"
                    :class="u.confirmedViolations > 0 ? 'bg-red-200' : 'bg-white/70'"
                  >
                    {{ u.confirmedViolations }} confirmed violation{{
                      u.confirmedViolations === 1 ? '' : 's'
                    }}
                  </span>
                  <span
                    v-if="u.role === 'moderator'"
                    class="rounded-full px-2 py-0.5 bg-[#7d1920] text-white"
                  >
                    moderator
                  </span>
                </div>
                <p v-if="u.status === 'banned' && u.banReason" class="text-sm text-gray-700 mt-1">
                  Ban reason: {{ u.banReason }}
                </p>
              </div>

              <!-- actions: banned -> Unban, active -> Ban -->
              <div class="shrink-0">
                <button
                  v-if="u.status === 'banned'"
                  @click="unban(u)"
                  :disabled="busyUser === u.id"
                  class="bg-white rounded-lg px-4 py-1.5 hover:bg-gray-200 cursor-pointer disabled:opacity-50"
                >
                  {{ busyUser === u.id ? 'Unbanning...' : 'Unban' }}
                </button>
                <button
                  v-else-if="canBan(u) && banOpenFor !== u.id"
                  @click="openBan(u)"
                  class="bg-red-700 text-white rounded-lg px-4 py-1.5 hover:bg-red-600 cursor-pointer"
                >
                  Ban
                </button>
              </div>
            </div>

            <!-- ban form: a reason is required by the server -->
            <div v-if="banOpenFor === u.id" class="mt-3 flex flex-col sm:flex-row gap-2">
              <input
                v-model="banReason[u.id]"
                @input="userError[u.id] = ''"
                @keyup.enter="confirmBan(u)"
                class="field flex-1 !mt-0"
                placeholder="Reason for the ban"
              />
              <button
                @click="confirmBan(u)"
                :disabled="busyUser === u.id"
                class="bg-red-700 text-white rounded-lg px-4 py-1.5 hover:bg-red-600 cursor-pointer disabled:opacity-50"
              >
                {{ busyUser === u.id ? 'Banning...' : 'Confirm Ban' }}
              </button>
              <button
                @click="banOpenFor = null"
                class="bg-white rounded-lg px-4 py-1.5 hover:bg-gray-200 cursor-pointer"
              >
                Cancel
              </button>
            </div>

            <p v-if="userError[u.id]" class="text-red-800 text-xs mt-1">{{ userError[u.id] }}</p>
          </article>

          <p
            v-if="reportStore.users.length === 0"
            class="mt-4 rounded-xl bg-white/50 px-6 py-8 text-center"
          >
            {{ reportStore.errorState || 'No users found.' }}
          </p>
        </template>
      </section>
    </div>
  </main>

  <!-- report details popup -->
  <div
    v-if="showDetails"
    class="fixed inset-0 z-50 bg-black/40 flex justify-center items-center p-5"
    @click.self="closeReport"
  >
    <div class="w-130 max-h-full overflow-y-auto rounded-xl bg-[#ffc457] border-transparent px-8 py-6">
      <p v-if="!report && !actionError">Loading...</p>

      <template v-if="report">
        <div class="flex justify-between items-start mb-3">
          <h2 class="text-2xl">Report #{{ report.id }}</h2>
          <span class="rounded-full px-2 py-0.5 text-sm" :class="statusColor[report.status]">
            {{ report.status }}
          </span>
        </div>

        <p class="text-sm text-gray-700">
          {{ report.targetType === 'review' ? 'Review' : 'Account' }} #{{ report.targetId }} ·
          reported by user #{{ report.reporterId }} · {{ formatDate(report.createdAt) }}
        </p>

        <h3 class="font-semibold mt-4">Reason for report</h3>
        <p class="bg-white/70 rounded-lg px-4 py-2 mt-1">{{ report.reason }}</p>

        <!-- the reported review -->
        <template v-if="report.review">
          <h3 class="font-semibold mt-4">
            Reported review
            <span class="text-sm font-normal text-gray-700">
              by user #{{ report.review.reviewerId }} about user #{{ report.review.revieweeId }}
            </span>
          </h3>
          <div class="bg-white/70 rounded-lg px-4 py-3 mt-1">
            <div class="flex flex-wrap items-center gap-2">
              <span class="text-[#7d1920]"
                >{{ '★'.repeat(report.review.rating)
                }}<span class="text-black/20">{{
                  '★'.repeat(5 - report.review.rating)
                }}</span></span
              >
              <span
                v-for="word in report.review.keywords || []"
                :key="word"
                class="text-xs bg-[#fcd895] rounded-full px-2 py-0.5"
                >#{{ word }}</span
              >
              <span v-if="report.review.deletedAt" class="text-xs text-red-800">(removed)</span>
            </div>
            <p class="mt-1">{{ report.review.message }}</p>
          </div>
        </template>

        <!-- already decided -->
        <p v-if="report.status !== 'pending'" class="mt-4 text-sm">
          <strong>Decision:</strong> {{ report.moderatorReasoning }}
        </p>

        <!-- decision form -->
        <div class="mt-4">
          <label for="reasoningInput" class="font-semibold">Your reasoning</label>
          <textarea
            id="reasoningInput"
            v-model="reasoning"
            @input="actionError = ''"
            rows="3"
            class="field resize-none focus:outline-none focus:ring-2 focus:ring-[#9e2028]"
            placeholder="Why are you confirming, denying or banning?"
          ></textarea>
        </div>
      </template>

      <p v-if="actionError" class="text-red-800 text-xs mt-2">{{ actionError }}</p>

      <div class="flex flex-wrap gap-2 mt-4">
        <template v-if="report?.status === 'pending'">
          <button
            @click="act('confirm')"
            :disabled="isActing"
            class="bg-[#7d1920] text-white rounded-lg px-4 py-1.5 hover:bg-[#9e2028] cursor-pointer disabled:opacity-50"
            :title="report.targetType === 'review' ? 'Confirming removes the review' : ''"
          >
            Confirm{{ report.targetType === 'review' ? ' & Remove Review' : '' }}
          </button>
          <button
            @click="act('deny')"
            :disabled="isActing"
            class="bg-white rounded-lg px-4 py-1.5 hover:bg-gray-200 cursor-pointer disabled:opacity-50"
          >
            Deny
          </button>
        </template>

        <button
          v-if="userToBan"
          @click="act('ban')"
          :disabled="isActing"
          class="bg-red-700 text-white rounded-lg px-4 py-1.5 hover:bg-red-600 cursor-pointer disabled:opacity-50"
        >
          Ban User #{{ userToBan }}
        </button>

        <button
          @click="closeReport"
          class="ml-auto bg-white rounded-lg px-4 py-1.5 hover:bg-gray-200 cursor-pointer"
        >
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<style scoped>
.field {
  display: block;
  box-sizing: border-box;
  width: 100%;
  margin-top: 4px;
  padding: 6px 14px;
  border-radius: 12px;
  background-color: white;
}
</style>
