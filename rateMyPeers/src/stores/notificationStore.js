import { defineStore } from 'pinia'
import { ref, computed, watch } from 'vue'

export const useNotificationStore = defineStore('notificationStore', () => {
  // popup message (top right)
  const notifMsg = ref('')
  const msgIsVisible = ref(false)

  // notification history (bell)
  const notifications = ref(loadSaved())

  const unreadCount = computed(() => notifications.value.filter((n) => !n.read).length)

  // keep notifications after a page refresh
  watch(
    notifications,
    (list) => {
      try {
        localStorage.setItem('notifications', JSON.stringify(list))
      } catch (e) {}
    },
    { deep: true },
  )

  function loadSaved() {
    try {
      return JSON.parse(localStorage.getItem('notifications')) || []
    } catch (e) {
      return []
    }
  }

  function addNotification(message) {
    notifications.value.unshift({
      id: Date.now() + Math.random(),
      message,
      time: Date.now(),
      read: false,
    })

    // only keep the 20 newest
    notifications.value = notifications.value.slice(0, 20)
  }

  // shows the popup AND adds it to the bell
  function showSuccess(msg = '', duration = 3000) {
    notifMsg.value = msg
    msgIsVisible.value = true

    if (msg) addNotification(msg)

    setTimeout(() => {
      notifMsg.value = ''
      msgIsVisible.value = false
    }, duration)
  }

  function markAllRead() {
    notifications.value.forEach((n) => (n.read = true))
  }

  function removeNotification(id) {
    notifications.value = notifications.value.filter((n) => n.id !== id)
  }

  function clearAll() {
    notifications.value = []
  }

  return {
    notifMsg,
    msgIsVisible,
    notifications,
    unreadCount,
    addNotification,
    showSuccess,
    markAllRead,
    removeNotification,
    clearAll,
  }
})
