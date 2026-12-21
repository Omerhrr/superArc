<template>
  <div class="min-h-screen flex flex-col">
    <header class="sticky top-0 z-40 border-b border-ink-border bg-ink/90 backdrop-blur">
      <div class="container-page flex items-center justify-between h-16">
        <NuxtLink to="/" class="flex items-center gap-2">
          <div class="w-8 h-8 rounded-lg bg-lime-neon flex items-center justify-center">
            <svg viewBox="0 0 24 24" class="w-5 h-5 text-black" fill="none" stroke="currentColor" stroke-width="2.5">
              <path d="M4 14l8-10v7h8l-8 10v-7H4z" stroke-linejoin="round" stroke-linecap="round" />
            </svg>
          </div>
          <span class="text-lg font-extrabold tracking-tight">Super<span class="text-lime-neon">Arc</span></span>
        </NuxtLink>

        <nav class="hidden md:flex items-center gap-1 text-sm font-medium">
          <NuxtLink to="/listings?type=bounty" class="px-3 py-2 rounded-lg text-muted hover:text-white hover:bg-ink-raised">Bounties</NuxtLink>
          <NuxtLink to="/listings?type=project" class="px-3 py-2 rounded-lg text-muted hover:text-white hover:bg-ink-raised">Projects</NuxtLink>
          <NuxtLink to="/listings?type=grant" class="px-3 py-2 rounded-lg text-muted hover:text-white hover:bg-ink-raised">Grants</NuxtLink>
          <NuxtLink to="/leaderboard" class="px-3 py-2 rounded-lg text-muted hover:text-white hover:bg-ink-raised">Leaderboard</NuxtLink>
        </nav>

        <div class="flex items-center gap-2">
          <template v-if="user">
            <NuxtLink v-if="user.role === 'sponsor'" to="/dashboard/new" class="btn-primary hidden sm:inline-flex">+ Create</NuxtLink>
            <NuxtLink v-if="user.role === 'sponsor'" to="/dashboard" class="btn-secondary hidden sm:inline-flex">Dashboard</NuxtLink>
            <NuxtLink :to="`/profile/${user.username}`" class="flex items-center gap-2 group">
              <div class="w-8 h-8 rounded-full flex items-center justify-center text-xs font-bold text-black"
                   :style="{ background: `hsl(${user.avatar_hue}, 90%, 65%)` }">
                {{ user.display_name.slice(0, 2).toUpperCase() }}
              </div>
              <span v-if="user.wallet_address" class="hidden xl:inline font-mono text-xs text-faint group-hover:text-lime-neon transition-colors">
                {{ user.wallet_address.slice(0, 6) }}...{{ user.wallet_address.slice(-4) }}
              </span>
            </NuxtLink>
            <button @click="logout" class="btn-ghost text-xs">Log out</button>
          </template>
          <template v-else-if="!loading">
            <NuxtLink to="/login" class="btn-secondary">Log in</NuxtLink>
            <NuxtLink to="/signup" class="btn-primary">Sign up</NuxtLink>
          </template>
        </div>
      </div>
    </header>

    <main class="flex-1">
      <slot />
    </main>

    <footer class="border-t border-ink-border mt-16">
      <div class="container-page py-8 flex flex-col sm:flex-row items-center justify-between gap-4 text-sm text-faint">
        <p>Built on <span class="text-white font-semibold">Arc</span> - stablecoin finance L1. Gas in USDC, settlement in seconds.</p>
        <div class="flex gap-6">
          <NuxtLink to="/listings" class="hover:text-white">Explore</NuxtLink>
          <NuxtLink to="/leaderboard" class="hover:text-white">Leaderboard</NuxtLink>
          <span class="font-mono text-xs">chain: arc | gas: USDC</span>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
const { user, loading, logout } = useAuth()
</script>
