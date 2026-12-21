<template>
  <div class="container-page py-10" v-if="profile">
    <div class="card p-8">
      <div class="flex flex-col sm:flex-row items-start sm:items-center gap-6">
        <div class="w-20 h-20 rounded-full flex items-center justify-center text-2xl font-bold text-black shrink-0"
             :style="{ background: `hsl(${profile.avatar_hue}, 90%, 62%)` }">
          {{ profile.display_name.slice(0, 2).toUpperCase() }}
        </div>
        <div class="flex-1 min-w-0">
          <div class="flex items-center gap-3 flex-wrap">
            <h1 class="text-2xl font-extrabold">{{ profile.display_name }}</h1>
            <span class="badge capitalize" :class="profile.role === 'sponsor' ? 'bg-sky-400/10 text-sky-300' : 'bg-lime-dim text-lime-neon'">
              {{ profile.role === "sponsor" ? "sponsor" : "member" }}
            </span>
            <XBadge :username="profile.x_username" :verified="profile.x_verified" />
          </div>
          <p class="text-muted mt-2 max-w-2xl">{{ profile.bio }}</p>
          <div class="mt-3 flex flex-wrap gap-2">
            <span v-for="s in profile.skills" :key="s" class="badge bg-lime-dim text-lime-neon">{{ s }}</span>
          </div>
          <div v-if="profile.wallet_address" class="mt-3 font-mono text-xs text-faint">
            payouts to <span class="text-muted">{{ profile.wallet_address.slice(0, 10) }}...{{ profile.wallet_address.slice(-6) }}</span> on Arc
          </div>
        </div>
        <div class="grid grid-cols-3 gap-4 text-center shrink-0">
          <div>
            <div class="font-mono text-xl font-bold text-lime-neon">{{ (profile.earned_usdc || 0).toLocaleString() }}</div>
            <div class="text-[10px] uppercase tracking-wider text-faint">USDC earned</div>
          </div>
          <div>
            <div class="font-mono text-xl font-bold">{{ profile.wins_count || 0 }}</div>
            <div class="text-[10px] uppercase tracking-wider text-faint">Wins</div>
          </div>
          <div>
            <div class="font-mono text-xl font-bold">{{ profile.submissions_count || 0 }}</div>
            <div class="text-[10px] uppercase tracking-wider text-faint">Submissions</div>
          </div>
        </div>
      </div>
    </div>

    <!-- Wins -->
    <h2 class="text-xl font-bold mt-10 mb-4">Winning submissions</h2>
    <div class="grid md:grid-cols-2 gap-4">
      <NuxtLink v-for="w in profile.wins" :key="w.listing_id" :to="`/listings/${w.listing_id}`" class="card card-hover p-5 flex items-center justify-between gap-4">
        <div class="min-w-0">
          <div class="badge bg-amber-400/10 text-amber-300 mb-2">{{ w.placement === 1 ? "1st place" : w.placement === 2 ? "2nd place" : w.placement + "th place" }}</div>
          <div class="font-semibold truncate">{{ w.title }}</div>
        </div>
        <div class="font-mono font-bold text-lime-neon shrink-0">+{{ w.reward_usdc.toLocaleString() }}</div>
      </NuxtLink>
      <div v-if="profile.wins_count === 0" class="card p-6 text-muted text-sm">No wins yet - keep shipping.</div>
    </div>

    <!-- X verification (self) -->
    <div v-if="isSelf" class="card p-7 mt-10">
      <div class="flex items-center justify-between flex-wrap gap-3">
        <div>
          <h2 class="font-bold text-lg">X (Twitter) verification</h2>
          <p class="text-sm text-muted mt-1">Prove you own your X account to earn the verified badge.</p>
        </div>
        <XBadge :username="profile.x_username" :verified="profile.x_verified" :link="false" />
      </div>

      <div v-if="!xState.code" class="mt-5 flex flex-col sm:flex-row gap-3 sm:items-end">
        <div class="flex-1">
          <label class="label">X handle</label>
          <input v-model="xHandle" class="input" placeholder="yourhandle" />
        </div>
        <button @click="xStart" class="btn-primary shrink-0" :disabled="!xHandle || xBusy">
          {{ xBusy ? "Generating..." : "Start verification" }}
        </button>
      </div>

      <div v-else class="mt-5 space-y-4">
        <div class="card p-4 bg-ink-raised/60">
          <div class="text-xs uppercase tracking-wider text-faint">Step 1 - add this code to your X name or bio on &#64;{{ xState.username }}</div>
          <div class="font-mono text-xl font-bold text-lime-neon mt-2">{{ xState.code }}</div>
          <p class="text-xs text-faint mt-2">In production SuperArc checks your profile via the X API. For this demo, confirm ownership by submitting your profile URL below.</p>
        </div>
        <div class="flex flex-col sm:flex-row gap-3 sm:items-end">
          <div class="flex-1">
            <label class="label">Step 2 - your profile URL</label>
            <input v-model="xUrl" class="input" placeholder="https://x.com/yourhandle" />
          </div>
          <button @click="xVerify" class="btn-primary shrink-0" :disabled="!xUrl || xBusy">Verify</button>
          <button @click="xReset" class="btn-ghost shrink-0">Cancel</button>
        </div>
        <div v-if="xError" class="text-sm text-red-400 bg-red-400/10 border border-red-400/30 rounded-lg px-3 py-2">{{ xError }}</div>
        <div v-if="xSuccess" class="text-sm text-lime-neon bg-lime-dim border border-lime-neon/30 rounded-lg px-3 py-2">Verified! Your badge is now live.</div>
      </div>
    </div>

    <!-- Edit profile (self) -->
    <div v-if="isSelf" class="card p-7 mt-10">
      <h2 class="font-bold text-lg mb-5">Edit profile</h2>
      <form @submit.prevent="save" class="grid sm:grid-cols-2 gap-4">
        <div>
          <label class="label">Display name</label>
          <input v-model="edit.display_name" class="input" />
        </div>
        <div>
          <label class="label">X / Twitter handle</label>
          <input v-model="edit.x_username" class="input" placeholder="yourhandle" />
        </div>
        <div class="sm:col-span-2">
          <label class="label">Bio</label>
          <textarea v-model="edit.bio" rows="3" class="input"></textarea>
        </div>
        <div>
          <label class="label">Skills (comma separated)</label>
          <input v-model="skillsText" class="input" placeholder="Solidity, Figma, Writing" />
        </div>
        <div>
          <label class="label">Arc wallet address</label>
          <input v-model="edit.wallet_address" class="input font-mono" placeholder="0x..." />
        </div>
        <div class="sm:col-span-2">
          <button class="btn-primary" type="submit" :disabled="saving">{{ saving ? "Saving..." : "Save changes" }}</button>
          <span v-if="saved" class="text-sm text-lime-neon ml-3">Saved</span>
        </div>
      </form>
    </div>

    <!-- My submissions (self) -->
    <div v-if="isSelf && (profile.my_submissions || []).length" class="mt-10">
      <h2 class="text-xl font-bold mb-4">My submissions</h2>
      <div class="card divide-y divide-ink-border">
        <NuxtLink v-for="s in profile.my_submissions" :key="s.id" :to="`/listings/${s.listing_id}`"
                  class="flex items-center justify-between gap-4 px-5 py-4 hover:bg-ink-raised/50">
          <div class="min-w-0">
            <div class="font-semibold text-sm truncate">{{ s.listing_title }}</div>
            <div class="text-xs text-faint font-mono">{{ new Date(s.submitted_at).toLocaleDateString() }}</div>
          </div>
          <span class="badge shrink-0" :class="s.status === 'accepted' ? 'bg-lime-dim text-lime-neon' : s.status === 'rejected' ? 'bg-red-400/10 text-red-300' : 'bg-ink-raised text-muted border border-ink-border'">
            {{ s.status }}
          </span>
        </NuxtLink>
      </div>
    </div>
  </div>
  <div v-else class="container-page py-20 text-center text-muted">Loading profile...</div>
</template>

<script setup>
const route = useRoute()
const { user } = useAuth()
const profile = ref(null)
const saved = ref(false)
const saving = ref(false)
const edit = ref({ display_name: "", bio: "", x_username: "", wallet_address: "" })
const skillsText = ref("")

const isSelf = computed(() => user.value && profile.value && user.value.username === profile.value.username)

async function load() {
  const data = await api(`/users/${route.params.username}`)
  profile.value = data.user
  edit.value = {
    display_name: data.user.display_name,
    bio: data.user.bio,
    x_username: data.user.x_username || "",
    wallet_address: data.user.wallet_address || "",
  }
  skillsText.value = (data.user.skills || []).join(", ")
}

async function save() {
  saving.value = true
  saved.value = false
  try {
    const body = {
      ...edit.value,
      skills: skillsText.value.split(",").map((s) => s.trim()).filter(Boolean),
    }
    await api("/users/me", { method: "PUT", body })
    await load()
    saved.value = true
  } catch (e) {}
  saving.value = false
}

// ---- X verification
const xHandle = ref("")
const xUrl = ref("")
const xBusy = ref(false)
const xError = ref("")
const xSuccess = ref(false)
const xState = ref({ code: "", username: "" })

async function xStart() {
  xBusy.value = true
  xError.value = ""
  xSuccess.value = false
  try {
    const d = await api("/users/me/x/start", { method: "POST", body: { x_username: xHandle.value } })
    xState.value = { code: d.code, username: d.x_username }
  } catch (e) {
    xError.value = e.message
  }
  xBusy.value = false
}

async function xVerify() {
  xBusy.value = true
  xError.value = ""
  try {
    await api("/users/me/x/verify", { method: "POST", body: { profile_url: xUrl.value } })
    xSuccess.value = true
    xState.value = { code: "", username: "" }
    await load()
  } catch (e) {
    xError.value = e.message
  }
  xBusy.value = false
}

function xReset() {
  xState.value = { code: "", username: "" }
  xUrl.value = ""
  xError.value = ""
}

onMounted(load)
</script>
