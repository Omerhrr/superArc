<template>
  <div class="container-page py-10">
    <div class="flex items-center justify-between flex-wrap gap-4">
      <div>
        <h1 class="text-3xl font-extrabold">Sponsor dashboard</h1>
        <p class="text-muted mt-2">Manage your listings, review submissions and release escrow.</p>
      </div>
      <NuxtLink to="/dashboard/new" class="btn-primary">+ Create listing</NuxtLink>
    </div>

    <div v-if="stats" class="mt-8 grid grid-cols-2 sm:grid-cols-4 gap-4">
      <div class="card p-5">
        <div class="font-mono text-2xl font-bold text-lime-neon">{{ stats.total_spent_usdc.toLocaleString() }}</div>
        <div class="text-xs uppercase tracking-wider text-faint mt-1">USDC paid out</div>
      </div>
      <div class="card p-5">
        <div class="font-mono text-2xl font-bold">{{ stats.listings.length }}</div>
        <div class="text-xs uppercase tracking-wider text-faint mt-1">Listings created</div>
      </div>
      <div class="card p-5">
        <div class="font-mono text-2xl font-bold">{{ stats.listings.filter(l => l.status === "open").length }}</div>
        <div class="text-xs uppercase tracking-wider text-faint mt-1">Open</div>
      </div>
      <div class="card p-5">
        <div class="font-mono text-2xl font-bold">{{ stats.listings.reduce((a, l) => a + l.pending_submissions, 0) }}</div>
        <div class="text-xs uppercase tracking-wider text-faint mt-1">Pending reviews</div>
      </div>
    </div>

    <div class="mt-10 space-y-4">
      <div v-for="l in stats?.listings || []" :key="l.id" class="card p-6">
        <div class="flex flex-wrap items-start justify-between gap-4">
          <div class="min-w-0 flex-1">
            <div class="flex items-center gap-2 flex-wrap">
              <span class="badge capitalize" :class="l.type === 'bounty' ? 'bg-lime-dim text-lime-neon' : l.type === 'project' ? 'bg-sky-400/10 text-sky-300' : 'bg-violet-400/10 text-violet-300'">{{ l.type }}</span>
              <span class="badge" :class="l.status === 'open' ? 'bg-sky-400/10 text-sky-300' : 'bg-white/10 text-muted'">{{ l.status }}</span>
              <span class="badge font-mono" :class="l.escrow_status === 'released' ? 'bg-lime-dim text-lime-neon' : 'bg-sky-400/10 text-sky-300'">escrow: {{ l.escrow_status }}</span>
              <span v-if="l.pending_submissions > 0" class="badge bg-amber-400/10 text-amber-300">{{ l.pending_submissions }} pending review{{ l.pending_submissions > 1 ? "s" : "" }}</span>
            </div>
            <NuxtLink :to="`/listings/${l.id}`" class="font-semibold text-lg mt-2 hover:text-lime-neon block">{{ l.title }}</NuxtLink>
            <div class="text-xs text-faint font-mono mt-1">{{ l.submissions_count }} submissions · deadline {{ new Date(l.deadline).toLocaleDateString() }}</div>
          </div>
          <div class="text-right">
            <div class="font-mono text-xl font-bold text-lime-neon">{{ l.reward_usdc.toLocaleString() }}</div>
            <div class="text-[10px] font-mono text-faint uppercase">USDC</div>
          </div>
        </div>

        <div v-if="openReview === l.id" class="mt-5 pt-5 border-t border-ink-border">
          <h3 class="font-semibold text-sm mb-3">Submissions</h3>
          <div v-if="reviewLoading" class="text-muted text-sm">Loading...</div>
          <div v-else class="space-y-3">
            <div v-for="s in submissions" :key="s.id" class="card p-4">
              <div class="flex items-start justify-between gap-4">
                <div class="min-w-0">
                  <div class="flex items-center gap-2">
                    <NuxtLink :to="`/profile/${s.user.username}`" class="font-semibold text-sm hover:text-lime-neon">{{ s.user.display_name }}</NuxtLink>
                    <span class="text-xs text-faint font-mono">@{{ s.user.username }}</span>
                    <span class="badge" :class="s.status === 'accepted' ? 'bg-lime-dim text-lime-neon' : s.status === 'rejected' ? 'bg-red-400/10 text-red-300' : 'bg-ink-raised text-muted border border-ink-border'">{{ s.status }}</span>
                  </div>
                  <a v-if="s.link" :href="s.link" target="_blank" class="text-sm text-lime-neon hover:underline break-all mt-1 block">{{ s.link }}</a>
                  <p v-if="s.content" class="text-sm text-muted mt-1.5">{{ s.content }}</p>
                </div>
                <div v-if="s.status === 'pending' && l.status === 'open'" class="flex gap-2 shrink-0">
                  <button @click="review(s, true)" class="btn-primary !px-3 !py-1.5 text-xs">Pick winner</button>
                  <button @click="review(s, false)" class="btn-secondary !px-3 !py-1.5 text-xs">Reject</button>
                </div>
              </div>
            </div>
            <div v-if="submissions.length === 0" class="text-muted text-sm">No submissions yet.</div>
          </div>
        </div>
        <button v-else @click="toggleReview(l)" class="mt-4 btn-secondary text-xs">Review submissions ({{ l.pending_submissions }})</button>
      </div>
      <div v-if="stats && stats.listings.length === 0" class="card p-10 text-center text-muted">
        You haven't created any listings yet.
        <NuxtLink to="/dashboard/new" class="text-lime-neon hover:underline ml-1">Post your first bounty</NuxtLink>
      </div>
    </div>
  </div>
</template>

<script setup>
const { user } = useAuth()
const stats = ref(null)
const openReview = ref(null)
const submissions = ref([])
const reviewLoading = ref(false)

async function load() {
  const data = await api("/users/me/dashboard")
  stats.value = data
}

async function toggleReview(l) {
  openReview.value = l.id
  reviewLoading.value = true
  const data = await api(`/listings/${l.id}/submissions`)
  submissions.value = data.submissions
  reviewLoading.value = false
}

async function review(s, accept) {
  try {
    await api(`/submissions/${s.id}/review`, { method: "POST", body: { accept } })
    await load()
    const l = stats.value.listings.find((x) => x.id === s.listing_id)
    if (l) await toggleReview(l)
  } catch (e) {
    alert(e.message)
  }
}

onMounted(async () => {
  const { user } = useAuth()
  if (!user.value) return navigateTo("/login")
  if (user.value.role !== "sponsor") return navigateTo("/")
  await load()
})
</script>
