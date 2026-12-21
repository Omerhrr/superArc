<template>
  <div class="container-page py-10" v-if="listing">
    <NuxtLink to="/listings" class="text-sm text-muted hover:text-white">&larr; Back to all opportunities</NuxtLink>

    <div class="mt-4 grid lg:grid-cols-3 gap-8">
      <!-- Main -->
      <div class="lg:col-span-2">
        <div class="card p-7">
          <div class="flex items-center gap-2 flex-wrap">
            <span class="badge capitalize"
                  :class="listing.type === 'bounty' ? 'bg-lime-dim text-lime-neon' : listing.type === 'project' ? 'bg-sky-400/10 text-sky-300' : 'bg-violet-400/10 text-violet-300'">
              {{ listing.type }}
            </span>
            <span class="badge bg-ink-raised text-muted border border-ink-border">{{ listing.category }}</span>
            <span class="badge bg-ink-raised text-muted border border-ink-border capitalize">{{ listing.status }}</span>
            <span class="badge font-mono" :class="escrowClass">
              escrow: {{ listing.escrow_status }}
            </span>
          </div>
          <h1 class="mt-4 text-2xl sm:text-3xl font-extrabold leading-tight">{{ listing.title }}</h1>

          <div class="mt-5 flex flex-wrap gap-x-8 gap-y-3 text-sm">
            <div>
              <div class="text-faint text-xs uppercase tracking-wider mb-0.5">Reward</div>
              <div class="font-mono font-bold text-xl text-lime-neon">{{ listing.reward_usdc.toLocaleString() }} USDC</div>
            </div>
            <div>
              <div class="text-faint text-xs uppercase tracking-wider mb-0.5">Winners</div>
              <div class="font-mono font-bold text-xl">{{ listing.winner_count }}</div>
            </div>
            <div>
              <div class="text-faint text-xs uppercase tracking-wider mb-0.5">Deadline</div>
              <div class="font-mono font-bold text-xl" :class="timeLeft === 'Closed' ? 'text-red-400' : ''">{{ timeLeft }}</div>
            </div>
            <div>
              <div class="text-faint text-xs uppercase tracking-wider mb-0.5">Submissions</div>
              <div class="font-mono font-bold text-xl">{{ listing.submissions_count ?? mySubsCount }}</div>
            </div>
          </div>

          <div class="mt-6 flex flex-wrap gap-2">
            <span v-for="s in listing.skills" :key="s" class="badge bg-lime-dim text-lime-neon">{{ s }}</span>
          </div>

          <div class="mt-7 pt-6 border-t border-ink-border">
            <h2 class="font-bold text-lg mb-3">About this {{ listing.type }}</h2>
            <p class="text-muted leading-relaxed whitespace-pre-line">{{ listing.description }}</p>
          </div>
        </div>

        <!-- Submit form -->
        <div v-if="canSubmit" class="card p-7 mt-6">
          <h2 class="font-bold text-lg mb-4">Submit your work</h2>
          <div v-if="submitError" class="mb-4 text-sm text-red-400 bg-red-400/10 border border-red-400/30 rounded-lg px-3 py-2">{{ submitError }}</div>
          <div v-if="submitted" class="text-sm text-lime-neon bg-lime-dim border border-lime-neon/30 rounded-lg px-3 py-2">
            Submission received. The sponsor will review it before the deadline.
          </div>
          <form v-else @submit.prevent="submit" class="space-y-4">
            <div>
              <label class="label">Submission link *</label>
              <input v-model="form.link" class="input" placeholder="https://github.com/you/project" required />
            </div>
            <div>
              <label class="label">Notes (optional)</label>
              <textarea v-model="form.content" rows="4" class="input" placeholder="Explain your approach, tech decisions, and anything the sponsor should know..."></textarea>
            </div>
            <button type="submit" class="btn-primary" :disabled="submitting || !form.link">
              {{ submitting ? "Submitting..." : "Submit entry" }}
            </button>
          </form>
        </div>

        <!-- Already submitted -->
        <div v-else-if="mySubmission" class="card p-7 mt-6">
          <h2 class="font-bold text-lg mb-3">Your submission</h2>
          <div class="flex items-center gap-3">
            <span class="badge" :class="mySubmission.status === 'accepted' ? 'bg-lime-dim text-lime-neon' : mySubmission.status === 'rejected' ? 'bg-red-400/10 text-red-300' : 'bg-ink-raised text-muted border border-ink-border'">
              {{ mySubmission.status }}
            </span>
            <a v-if="mySubmission.link" :href="mySubmission.link" target="_blank" class="text-sm text-lime-neon hover:underline truncate">{{ mySubmission.link }}</a>
          </div>
          <p v-if="mySubmission.content" class="text-sm text-muted mt-3">{{ mySubmission.content }}</p>
          <p v-if="mySubmission.status === 'accepted'" class="text-sm text-lime-neon mt-3 font-mono">
            Winner payout sent on Arc - check escrow transactions below.
          </p>
        </div>
      </div>

      <!-- Sidebar -->
      <div class="space-y-5">
        <div class="card p-6">
          <h3 class="text-xs uppercase tracking-wider text-faint font-semibold mb-4">Sponsor</h3>
          <NuxtLink :to="`/profile/${listing.sponsor.username}`" class="flex items-center gap-3">
            <div class="w-11 h-11 rounded-full flex items-center justify-center font-bold text-black text-sm"
                 :style="{ background: `hsl(${listing.sponsor.avatar_hue}, 85%, 62%)` }">
              {{ (listing.sponsor.org_name || listing.sponsor.display_name).slice(0, 2).toUpperCase() }}
            </div>
            <div>
              <div class="font-semibold hover:text-lime-neon">{{ listing.sponsor.org_name || listing.sponsor.display_name }}</div>
              <div class="mt-1"><XBadge :username="listing.sponsor.x_username" :verified="listing.sponsor.x_verified" :link="false" /></div>
            </div>
          </NuxtLink>
          <p class="text-sm text-muted mt-4 leading-relaxed">{{ listing.sponsor.bio }}</p>
        </div>

        <div class="card p-6">
          <h3 class="text-xs uppercase tracking-wider text-faint font-semibold mb-4">Escrow on Arc</h3>
          <div class="space-y-3">
            <div v-for="tx in listing.escrow_transactions" :key="tx.id" class="flex items-center justify-between gap-2">
              <div class="min-w-0">
                <div class="text-xs font-semibold capitalize" :class="tx.kind === 'fund' ? 'text-sky-300' : 'text-lime-neon'">{{ tx.kind }}</div>
                <div class="font-mono text-[10px] text-faint truncate">{{ tx.tx_hash.slice(0, 22) }}...</div>
              </div>
              <div class="font-mono text-sm font-bold shrink-0">{{ tx.amount_usdc.toLocaleString() }}</div>
            </div>
            <div v-if="!listing.escrow_transactions?.length" class="text-sm text-muted">Escrow not yet funded.</div>
          </div>
          <div v-if="chain" class="mt-4 pt-3 border-t border-ink-border text-[11px] font-mono text-faint leading-relaxed">
            escrow: <span class="text-muted">{{ chain.escrow_contract }}</span><br />
            network: {{ chain.chain_mode }} · chain {{ chain.chain_id }} · gas: {{ chain.gas_token }} · finality: &lt;1s
          </div>
        </div>
      </div>
    </div>
  </div>
  <div v-else class="container-page py-20 text-center text-muted">Loading listing...</div>
</template>

<script setup>
const route = useRoute()
const { user } = useAuth()
const listing = ref(null)
const chain = ref(null)
const mySubmission = ref(null)
const submitted = ref(false)
const submitError = ref("")
const submitting = ref(false)
const form = ref({ link: "", content: "" })

const timeLeft = computed(() => {
  if (!listing.value?.deadline) return "-"
  const d = Math.ceil((new Date(listing.value.deadline) - new Date()) / 86400000)
  return d > 0 ? d + " days" : "Closed"
})
const escrowClass = computed(() =>
  listing.value?.escrow_status === "released" ? "bg-lime-dim text-lime-neon"
    : listing.value?.escrow_status === "funded" ? "bg-sky-400/10 text-sky-300"
    : "bg-red-400/10 text-red-300"
)
const canSubmit = computed(() =>
  user.value && listing.value && listing.value.status === "open" &&
  listing.value.sponsor.username !== user.value.username && !mySubmission.value && !submitted.value
)
const mySubsCount = computed(() => (mySubmission.value || submitted.value) ? 1 : 0)

async function load() {
  api("/health").then((h) => (chain.value = h)).catch(() => {})
  const data = await api(`/listings/${route.params.id}`)
  listing.value = data.listing
  if (user.value) {
    if (listing.value.sponsor.username !== user.value.username) {
      const subs = await api(`/listings/${route.params.id}/submissions`).catch(() => null)
      // regular users cannot read sponsor's submission list; check own submission via dashboard endpoint fallback
    }
    const mine = await api(`/users/${user.value.username}`)
    const m = (mine.user.my_submissions || []).find((s) => s.listing_id === listing.value.id)
    if (m) mySubmission.value = m
  }
}

async function submit() {
  submitting.value = true
  submitError.value = ""
  try {
    await api(`/listings/${route.params.id}/submit`, { method: "POST", body: form.value })
    submitted.value = true
  } catch (e) {
    submitError.value = e.message
  }
  submitting.value = false
}

onMounted(load)
</script>
