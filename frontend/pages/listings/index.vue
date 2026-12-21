<template>
  <div class="container-page py-10">
    <h1 class="text-3xl font-extrabold">Explore opportunities</h1>
    <p class="text-muted mt-2">Bounties, projects and grants on the Arc network - all paid in USDC.</p>

    <!-- Type tabs -->
    <div class="mt-7 flex flex-wrap gap-2">
      <button v-for="t in types" :key="t.value" @click="setType(t.value)"
              class="btn capitalize"
              :class="type === t.value ? 'bg-lime-neon text-black' : 'border border-ink-border text-muted hover:text-white'">
        {{ t.label }}
      </button>
    </div>

    <!-- Filters -->
    <div class="mt-5 flex flex-col sm:flex-row gap-3">
      <input v-model="search" @input="debouncedLoad" class="input sm:max-w-sm" placeholder="Search opportunities..." />
      <select v-model="category" @change="load" class="input sm:w-44 bg-ink-raised">
        <option value="">All categories</option>
        <option v-for="c in categories" :key="c" :value="c">{{ c }}</option>
      </select>
      <select v-model="sort" @change="load" class="input sm:w-44 bg-ink-raised">
        <option value="newest">Newest</option>
        <option value="reward">Highest reward</option>
        <option value="oldest">Oldest</option>
      </select>
      <label class="btn-secondary btn cursor-pointer select-none">
        <input type="checkbox" v-model="openOnly" @change="load" class="accent-lime-neon" /> Open only
      </label>
    </div>

    <!-- Grid -->
    <div class="mt-8 grid md:grid-cols-2 gap-4">
      <ListingCard v-for="l in listings" :key="l.id" :listing="l" />
    </div>
    <div v-if="listings.length === 0 && !loading" class="card p-10 text-center text-muted mt-8">
      No opportunities match your filters. Try clearing the search.
    </div>
    <div v-if="loading" class="card p-10 text-center text-muted mt-8">Loading...</div>
  </div>
</template>

<script setup>
const route = useRoute()
const router = useRouter()
const types = [
  { value: "", label: "All" },
  { value: "bounty", label: "Bounties" },
  { value: "project", label: "Projects" },
  { value: "grant", label: "Grants" },
]
const categories = ["Design", "Development", "Content", "Other"]
const type = ref(route.query.type || "")
const category = ref("")
const search = ref("")
const sort = ref("newest")
const openOnly = ref(false)
const listings = ref([])
const loading = ref(true)

function setType(v) {
  type.value = v
  load()
}

function debouncedLoad() {
  clearTimeout(window.__sa_debounce)
  window.__sa_debounce = setTimeout(load, 300)
}

async function load() {
  loading.value = true
  const qs = new URLSearchParams()
  if (type.value) qs.set("type", type.value)
  if (category.value) qs.set("category", category.value)
  if (search.value) qs.set("search", search.value)
  if (sort.value) qs.set("sort", sort.value)
  if (openOnly.value) qs.set("status", "open")
  const data = await api(`/listings?${qs.toString()}`)
  listings.value = data.listings
  loading.value = false
}

watch(type, (v) => {
  router.replace({ query: { ...route.query, type: v || undefined } })
})

onMounted(load)
</script>
