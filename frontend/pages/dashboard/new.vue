<template>
  <div class="container-page py-10 max-w-2xl">
    <h1 class="text-3xl font-extrabold">Create a listing</h1>
    <p class="text-muted mt-2">Fund it with USDC escrow the moment it goes live on Arc.</p>

    <div class="card p-7 mt-8">
      <div v-if="error" class="mb-5 text-sm text-red-400 bg-red-400/10 border border-red-400/30 rounded-lg px-3 py-2">{{ error }}</div>

      <div class="grid grid-cols-3 gap-3 mb-6">
        <button v-for="t in types" :key="t.value" @click="form.type = t.value"
                class="card p-3 text-center" :class="form.type === t.value ? 'border-lime-neon bg-lime-dim' : ''">
          <div class="font-semibold text-sm capitalize">{{ t.label }}</div>
          <div class="text-[10px] text-muted mt-0.5">{{ t.hint }}</div>
        </button>
      </div>

      <form @submit.prevent="submit" class="space-y-4">
        <div>
          <label class="label">Title</label>
          <input v-model="form.title" class="input" placeholder="Build a USDC payment widget for Arc" required minlength="8" />
        </div>
        <div class="grid sm:grid-cols-2 gap-4">
          <div>
            <label class="label">Reward (USDC)</label>
            <input v-model.number="form.reward_usdc" type="number" min="50" class="input font-mono" placeholder="1000" required />
          </div>
          <div>
            <label class="label">Winner count</label>
            <input v-model.number="form.winner_count" type="number" min="1" max="20" class="input font-mono" />
          </div>
        </div>
        <div class="grid sm:grid-cols-2 gap-4">
          <div>
            <label class="label">Category</label>
            <select v-model="form.category" class="input bg-ink-raised" required>
              <option value="" disabled>Select category</option>
              <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
            </select>
          </div>
          <div>
            <label class="label">Deadline (days from now)</label>
            <input v-model.number="form.deadline_days" type="number" min="1" max="180" class="input font-mono" />
          </div>
        </div>
        <div>
          <label class="label">Skills (comma separated)</label>
          <input v-model="skillsText" class="input" placeholder="Solidity, React, Figma" />
        </div>
        <div>
          <label class="label">Description (min 50 chars)</label>
          <textarea v-model="form.description" rows="8" class="input"
                    placeholder="Describe the task, requirements, deliverables and judging criteria..." required minlength="50"></textarea>
        </div>

        <div class="card p-4 bg-ink-raised/60 text-sm">
          <div class="flex items-center justify-between">
            <span class="text-muted">Escrow funding</span>
            <span class="font-mono font-bold text-lime-neon">{{ (form.reward_usdc || 0).toLocaleString() }} USDC</span>
          </div>
          <p class="text-xs text-faint mt-2 leading-relaxed">
            On submit, {{ (form.reward_usdc || 0).toLocaleString() }} USDC is simulated as locked in Arc escrow
            (tx hash generated). Funds are released to winners when you pick them - they're guaranteed to get paid.
          </p>
        </div>

        <button type="submit" class="btn-primary w-full" :disabled="busy">
          {{ busy ? "Funding escrow and publishing..." : `Publish & fund ${form.type} escrow` }}
        </button>
      </form>
    </div>
  </div>
</template>

<script setup>
const types = [
  { value: "bounty", label: "Bounty", hint: "Short-term contest" },
  { value: "project", label: "Project", hint: "Longer engagement" },
  { value: "grant", label: "Grant", hint: "Funding program" },
]
const categories = ["Design", "Development", "Content", "Other"]
const form = ref({ type: "bounty", title: "", reward_usdc: 500, winner_count: 1, category: "", deadline_days: 14, description: "" })
const skillsText = ref("")
const error = ref("")
const busy = ref(false)

async function submit() {
  busy.value = true
  error.value = ""
  try {
    const body = {
      ...form.value,
      skills: skillsText.value.split(",").map((s) => s.trim()).filter(Boolean),
    }
    const data = await api("/listings", { method: "POST", body })
    navigateTo(`/listings/${data.listing.id}`)
  } catch (e) {
    error.value = e.message
  }
  busy.value = false
}

onMounted(async () => {
  const { user } = useAuth()
  if (!user.value) return navigateTo("/login")
  if (user.value.role !== "sponsor") {
    error.value = "Only sponsor accounts can create listings. Sign up as a sponsor."
  }
})
</script>
