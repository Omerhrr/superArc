<template>
  <div class="container-page py-16 max-w-md">
    <div class="card p-8">
      <h1 class="text-2xl font-extrabold">Welcome back</h1>
      <p class="text-muted text-sm mt-1">Log in to start earning USDC on Arc.</p>
      <div v-if="error" class="mt-5 text-sm text-red-400 bg-red-400/10 border border-red-400/30 rounded-lg px-3 py-2">{{ error }}</div>

      <!-- Wallet connect -->
      <button @click="connectWallet" :disabled="walletBusy" class="btn-secondary w-full mt-6 py-3">
        <svg viewBox="0 0 24 24" class="w-4 h-4" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="3" y="6" width="18" height="13" rx="2" /><path d="M16 12h.01" />
        </svg>
        {{ walletBusy ? "Waiting for signature..." : "Connect Wallet" }}
      </button>
      <button @click="demoWallet" :disabled="walletBusy" class="btn-ghost w-full text-xs mt-2">
        No extension? Use a demo wallet
      </button>

      <div class="flex items-center gap-3 my-5">
        <div class="flex-1 h-px bg-ink-border"></div>
        <span class="text-xs text-faint">or email</span>
        <div class="flex-1 h-px bg-ink-border"></div>
      </div>

      <form @submit.prevent="submit" class="space-y-4">
        <div>
          <label class="label">Email</label>
          <input v-model="email" type="email" class="input" placeholder="you@builder.dev" required />
        </div>
        <div>
          <label class="label">Password</label>
          <input v-model="password" type="password" class="input" placeholder="••••••••" required />
        </div>
        <button type="submit" class="btn-primary w-full" :disabled="busy">{{ busy ? "Logging in..." : "Log in" }}</button>
      </form>
      <p class="text-sm text-muted mt-5 text-center">
        New to SuperArc? <NuxtLink to="/signup" class="text-lime-neon hover:underline">Create an account</NuxtLink>
      </p>
    </div>
    <div class="card p-4 mt-4 text-xs text-muted font-mono">
      demo accounts: maya@builder.dev (member) or circle@arc.dev (sponsor) - password: password123
    </div>
  </div>
</template>

<script setup>
const { login, walletConnect } = useAuth()
const email = ref("")
const password = ref("")
const error = ref("")
const busy = ref(false)
const walletBusy = ref(false)

async function submit() {
  busy.value = true
  error.value = ""
  try {
    await login(email.value, password.value)
    navigateTo("/listings")
  } catch (e) {
    error.value = e.message
  }
  busy.value = false
}

async function connectWallet() {
  walletBusy.value = true
  error.value = ""
  try {
    await walletConnect()
    navigateTo("/listings")
  } catch (e) {
    error.value = e.message
  }
  walletBusy.value = false
}

async function demoWallet() {
  walletBusy.value = true
  error.value = ""
  try {
    const data = await api("/auth/wallet/demo", { method: "POST", body: {} })
    localStorage.setItem("superarc_token", data.token)
    useAuth().user.value = data.user
    navigateTo("/listings")
  } catch (e) {
    error.value = e.message
  }
  walletBusy.value = false
}
</script>
