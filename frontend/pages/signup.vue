<template>
  <div class="container-page py-16 max-w-lg">
    <div class="card p-8">
      <h1 class="text-2xl font-extrabold">Join SuperArc</h1>
      <p class="text-muted text-sm mt-1">One profile. Every bounty, project and grant on Arc.</p>

      <div class="mt-6 grid grid-cols-2 gap-3">
        <button @click="form.role = 'member'"
                class="card p-4 text-left"
                :class="form.role === 'member' ? 'border-lime-neon bg-lime-dim' : ''">
          <div class="font-semibold text-sm">I want to earn</div>
          <div class="text-xs text-muted mt-1">Submit to bounties and win USDC</div>
        </button>
        <button @click="form.role = 'sponsor'"
                class="card p-4 text-left"
                :class="form.role === 'sponsor' ? 'border-lime-neon bg-lime-dim' : ''">
          <div class="font-semibold text-sm">I want to hire</div>
          <div class="text-xs text-muted mt-1">Post bounties funded in USDC escrow</div>
        </button>
      </div>

      <div v-if="error" class="mt-5 text-sm text-red-400 bg-red-400/10 border border-red-400/30 rounded-lg px-3 py-2">{{ error }}</div>

      <form @submit.prevent="submit" class="mt-6 space-y-4">
        <div class="grid sm:grid-cols-2 gap-4">
          <div>
            <label class="label">Display name</label>
            <input v-model="form.display_name" class="input" placeholder="Maya Okafor" required />
          </div>
          <div>
            <label class="label">Username</label>
            <input v-model="form.username" class="input font-mono" placeholder="mayacodes" required />
          </div>
        </div>
        <div>
          <label class="label">Email</label>
          <input v-model="form.email" type="email" class="input" placeholder="you@builder.dev" required />
        </div>
        <div>
          <label class="label">Password (min 8 chars)</label>
          <input v-model="form.password" type="password" class="input" placeholder="••••••••" required minlength="8" />
        </div>
        <div v-if="form.role === 'sponsor'">
          <label class="label">Organization name</label>
          <input v-model="form.org_name" class="input" placeholder="Acme Protocol" />
        </div>
        <div>
          <label class="label">Arc wallet address (for payouts)</label>
          <input v-model="form.wallet_address" class="input font-mono" placeholder="0x..." />
        </div>
        <button type="submit" class="btn-primary w-full" :disabled="busy">
          {{ busy ? "Creating account..." : form.role === "sponsor" ? "Create sponsor account" : "Create member account" }}
        </button>
      </form>
      <p class="text-sm text-muted mt-5 text-center">
        Already have an account? <NuxtLink to="/login" class="text-lime-neon hover:underline">Log in</NuxtLink>
      </p>
    </div>
  </div>
</template>

<script setup>
const { register } = useAuth()
const form = ref({ role: "member", display_name: "", username: "", email: "", password: "", org_name: "", wallet_address: "" })
const error = ref("")
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ""
  try {
    await register(form.value)
    navigateTo(form.value.role === "sponsor" ? "/dashboard" : "/listings")
  } catch (e) {
    error.value = e.message
  }
  busy.value = false
}
</script>
