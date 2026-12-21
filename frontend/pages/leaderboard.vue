<template>
  <div class="container-page py-10">
    <h1 class="text-3xl font-extrabold">Leaderboard</h1>
    <p class="text-muted mt-2">Top earners on SuperArc - USDC paid out from Arc escrow.</p>

    <div class="card mt-8 divide-y divide-ink-border">
      <div class="grid grid-cols-12 px-5 py-3 text-xs uppercase tracking-wider text-faint font-semibold">
        <div class="col-span-1">#</div>
        <div class="col-span-6">Member</div>
        <div class="col-span-2 text-right">Wins</div>
        <div class="col-span-3 text-right">Earned</div>
      </div>
      <div v-for="(u, i) in rows" :key="u.id"
           class="grid grid-cols-12 items-center px-5 py-4 hover:bg-ink-raised/50 transition-colors"
           :class="i < 3 ? 'bg-lime-dim/40' : ''">
        <div class="col-span-1 font-mono font-bold" :class="i === 0 ? 'text-lime-neon text-lg' : i < 3 ? 'text-lime-soft' : 'text-faint'">{{ i + 1 }}</div>
        <div class="col-span-6 flex items-center gap-3 min-w-0">
          <div class="w-10 h-10 rounded-full flex items-center justify-center text-xs font-bold text-black shrink-0"
               :style="{ background: `hsl(${u.avatar_hue}, 90%, 65%)` }">
            {{ u.display_name.slice(0, 2).toUpperCase() }}
          </div>
          <div class="min-w-0">
            <NuxtLink :to="`/profile/${u.username}`" class="font-semibold hover:text-lime-neon truncate block">{{ u.display_name }}</NuxtLink>
            <div class="text-xs text-faint font-mono">@{{ u.username }}</div>
          </div>
          <div class="hidden xl:flex gap-1.5 ml-2">
            <span v-for="s in u.skills.slice(0, 2)" :key="s" class="badge bg-ink-raised text-muted border border-ink-border">{{ s }}</span>
          </div>
        </div>
        <div class="col-span-2 text-right font-mono text-muted">{{ u.wins }}</div>
        <div class="col-span-3 text-right font-mono font-bold text-lime-neon">{{ u.earned_usdc.toLocaleString() }} USDC</div>
      </div>
      <div v-if="rows.length === 0" class="px-5 py-8 text-muted">No winners yet. Be the first to claim a bounty.</div>
    </div>
  </div>
</template>

<script setup>
const rows = ref([])
onMounted(async () => {
  const data = await api("/leaderboard")
  rows.value = data.leaderboard
})
</script>
