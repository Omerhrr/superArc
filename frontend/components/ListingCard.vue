<template>
  <NuxtLink :to="`/listings/${listing.id}`" class="card card-hover block p-5 group">
    <div class="flex items-start justify-between gap-3">
      <div class="flex items-center gap-2 flex-wrap">
        <span class="badge capitalize"
              :class="listing.type === 'bounty' ? 'bg-lime-dim text-lime-neon' : listing.type === 'project' ? 'bg-sky-400/10 text-sky-300' : 'bg-violet-400/10 text-violet-300'">
          {{ listing.type }}
        </span>
        <span v-if="listing.status === 'completed'" class="badge bg-white/10 text-muted">Completed</span>
        <span class="badge bg-ink-raised text-muted border border-ink-border">{{ listing.category }}</span>
      </div>
      <div class="text-right shrink-0">
        <div class="font-mono font-bold text-lg text-lime-neon group-hover:text-lime-soft">{{ listing.reward_usdc.toLocaleString() }}</div>
        <div class="text-[10px] font-mono text-faint uppercase tracking-wider">USDC</div>
      </div>
    </div>
    <h3 class="mt-3 font-semibold text-base leading-snug group-hover:text-lime-neon transition-colors line-clamp-2">{{ listing.title }}</h3>
    <p class="mt-1.5 text-sm text-muted line-clamp-2">{{ listing.description }}</p>
    <div class="mt-4 flex items-center justify-between text-xs text-faint">
      <div class="flex items-center gap-2">
        <div class="w-6 h-6 rounded-full flex items-center justify-center text-[10px] font-bold text-black"
             :style="{ background: `hsl(${listing.sponsor?.avatar_hue ?? 120}, 80%, 60%)` }">
          {{ (listing.sponsor?.org_name || listing.sponsor?.display_name || 'S').slice(0, 2).toUpperCase() }}
        </div>
        <span>{{ listing.sponsor?.org_name || listing.sponsor?.display_name }}</span>
      </div>
      <div class="flex items-center gap-3">
        <span class="font-mono">{{ listing.submissions_count ?? 0 }} subs</span>
        <span v-if="listing.deadline" class="font-mono">{{ daysLeft }} left</span>
      </div>
    </div>
  </NuxtLink>
</template>

<script setup>
const props = defineProps({ listing: { type: Object, required: true } })
const daysLeft = computed(() => {
  if (!props.listing.deadline) return ""
  const d = Math.ceil((new Date(props.listing.deadline) - new Date()) / 86400000)
  return d > 0 ? d + "d" : "ended"
})
</script>
