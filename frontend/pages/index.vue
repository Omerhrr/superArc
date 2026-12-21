<template>
  <div>
    <!-- Hero -->
    <section class="relative overflow-hidden border-b border-ink-border">
      <div class="absolute inset-0 pointer-events-none opacity-60"
           style="background: radial-gradient(600px 300px at 80% 0%, rgba(191,255,60,0.08), transparent), radial-gradient(500px 260px at 10% 100%, rgba(191,255,60,0.05), transparent)"></div>
      <div class="container-page relative py-16 sm:py-24">
        <div class="max-w-3xl">
          <div class="badge bg-lime-dim text-lime-neon font-mono mb-5">built on the arc network · gas in USDC</div>
          <h1 class="text-4xl sm:text-6xl font-extrabold tracking-tight leading-[1.05]">
            Turn your skills into<br /><span class="text-lime-neon">USDC opportunities.</span>
          </h1>
          <p class="mt-5 text-lg text-muted max-w-2xl">
            Discover bounties, freelance projects and grants in the Arc ecosystem. One profile, instant stablecoin payouts, no volatile gas tokens.
          </p>
          <div class="mt-8 flex flex-wrap gap-3">
            <NuxtLink to="/listings" class="btn-primary text-base px-6 py-3">Explore opportunities</NuxtLink>
            <NuxtLink to="/signup" class="btn-secondary text-base px-6 py-3">Start earning</NuxtLink>
          </div>
        </div>

        <!-- Stats -->
        <div class="mt-14 grid grid-cols-2 sm:grid-cols-4 gap-4">
          <div v-for="s in statBlocks" :key="s.label" class="card p-5">
            <div class="font-mono text-2xl sm:text-3xl font-bold text-white">{{ s.value }}</div>
            <div class="mt-1 text-xs uppercase tracking-wider text-faint">{{ s.label }}</div>
          </div>
        </div>
      </div>
    </section>

    <!-- Featured -->
    <section class="container-page py-14">
      <div class="flex items-end justify-between mb-6">
        <div>
          <h2 class="text-2xl font-bold">Featured opportunities</h2>
          <p class="text-muted text-sm mt-1">Fresh USDC-funded work on Arc, escrowed on creation.</p>
        </div>
        <NuxtLink to="/listings" class="btn-secondary">View all</NuxtLink>
      </div>
      <div class="grid md:grid-cols-2 gap-4">
        <ListingCard v-for="l in featured" :key="l.id" :listing="l" />
        <div v-if="featured.length === 0" class="text-muted">Loading featured listings...</div>
      </div>
    </section>

    <!-- How it works -->
    <section class="border-y border-ink-border bg-ink-surface/50">
      <div class="container-page py-14">
        <h2 class="text-2xl font-bold mb-8">How it works</h2>
        <div class="grid sm:grid-cols-3 gap-6">
          <div v-for="(step, i) in steps" :key="i" class="card p-6">
            <div class="w-9 h-9 rounded-full bg-lime-dim text-lime-neon font-mono font-bold flex items-center justify-center mb-4">{{ i + 1 }}</div>
            <h3 class="font-semibold text-lg">{{ step.title }}</h3>
            <p class="mt-2 text-sm text-muted leading-relaxed">{{ step.text }}</p>
          </div>
        </div>
      </div>
    </section>

    <!-- Leaderboard + Activity -->
    <section class="container-page py-14 grid lg:grid-cols-2 gap-8">
      <div>
        <div class="flex items-end justify-between mb-5">
          <h2 class="text-2xl font-bold">Top earners</h2>
          <NuxtLink to="/leaderboard" class="text-sm text-lime-neon hover:underline">Full leaderboard</NuxtLink>
        </div>
        <div class="card divide-y divide-ink-border">
          <div v-for="(u, i) in topEarners" :key="u.id" class="flex items-center gap-3 p-4">
            <span class="font-mono text-faint w-6">{{ i + 1 }}</span>
            <div class="w-9 h-9 rounded-full flex items-center justify-center text-xs font-bold text-black"
                 :style="{ background: `hsl(${u.avatar_hue}, 90%, 65%)` }">
              {{ u.display_name.slice(0, 2).toUpperCase() }}
            </div>
            <NuxtLink :to="`/profile/${u.username}`" class="flex-1 min-w-0">
              <div class="font-semibold text-sm truncate">{{ u.display_name }}</div>
              <div class="text-xs text-faint font-mono">@{{ u.username }}</div>
            </NuxtLink>
            <div class="text-right">
              <div class="font-mono font-bold text-lime-neon">{{ u.earned_usdc.toLocaleString() }} USDC</div>
              <div class="text-xs text-faint">{{ u.wins }} win{{ u.wins > 1 ? "s" : "" }}</div>
            </div>
          </div>
          <div v-if="topEarners.length === 0" class="p-4 text-muted text-sm">Loading leaderboard...</div>
        </div>
      </div>
      <div>
        <h2 class="text-2xl font-bold mb-5">Live activity</h2>
        <div class="card divide-y divide-ink-border max-h-[430px] overflow-y-auto">
          <div v-for="a in activity" :key="a.id" class="flex items-start gap-3 p-4">
            <span class="badge shrink-0 mt-0.5 capitalize"
                  :class="a.kind === 'payout' ? 'bg-lime-dim text-lime-neon' : a.kind === 'winner' ? 'bg-amber-400/10 text-amber-300' : 'bg-ink-raised text-muted border border-ink-border'">
              {{ a.kind === "new_listing" ? "new" : a.kind }}
            </span>
            <p class="text-sm text-muted leading-snug">{{ a.message }}</p>
          </div>
          <div v-if="activity.length === 0" class="p-4 text-muted text-sm">Loading activity...</div>
        </div>
      </div>
    </section>

    <!-- CTA -->
    <section class="container-page pb-16">
      <div class="card p-10 text-center relative overflow-hidden">
        <div class="absolute inset-0 pointer-events-none" style="background: radial-gradient(400px 180px at 50% 0%, rgba(191,255,60,0.1), transparent)"></div>
        <h2 class="relative text-3xl font-extrabold">Ready to earn on Arc?</h2>
        <p class="relative text-muted mt-3 max-w-xl mx-auto">Create one profile and start applying to USDC-funded bounties today. Sponsors: fund escrow and get work shipped in days.</p>
        <div class="relative mt-7 flex justify-center gap-3">
          <NuxtLink to="/signup" class="btn-primary px-6 py-3">Create free profile</NuxtLink>
          <NuxtLink to="/dashboard/new" class="btn-secondary px-6 py-3">Post a bounty</NuxtLink>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
const featured = ref([])
const activity = ref([])
const topEarners = ref([])
const stats = ref({ total_earned_usdc: 0, listings_count: 0, open_listings: 0, users_count: 0 })

const statBlocks = computed(() => [
  { label: "Total earned on Arc", value: `${(stats.value.total_earned_usdc / 1000).toFixed(1)}K+` },
  { label: "Opportunities listed", value: stats.value.listings_count.toLocaleString() },
  { label: "Open right now", value: stats.value.open_listings.toLocaleString() },
  { label: "Members", value: stats.value.users_count.toLocaleString() },
])

const steps = [
  { title: "Fund escrow in USDC", text: "Sponsors post a bounty or project and fund it with USDC. Funds are locked in escrow the moment the listing goes live - winners are guaranteed to get paid." },
  { title: "Submit your work", text: "Browse bounties by skill, ship your work and submit a link before the deadline. Every submission is tracked and visible to the sponsor." },
  { title: "Get paid on Arc", text: "Sponsors pick winners, escrow releases USDC directly to your wallet. Sub-second settlement, dollar-denominated fees." },
]

onMounted(async () => {
  const [f, s, lb, act] = await Promise.all([
    api("/listings/featured"),
    api("/stats"),
    api("/leaderboard"),
    api("/activity"),
  ])
  featured.value = f.listings.slice(0, 4)
  stats.value = s
  topEarners.value = lb.leaderboard.slice(0, 5)
  activity.value = act.activity.slice(0, 12)
})
</script>
