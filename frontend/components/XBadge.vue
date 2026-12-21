<template>
  <span v-if="username" class="badge inline-flex items-center gap-1"
        :class="verified ? 'bg-sky-400/10 text-sky-300' : 'bg-ink-raised text-muted border border-ink-border'"
        :title="verified ? 'X account verified' : 'X account not verified'">
    <svg viewBox="0 0 24 24" class="w-3 h-3" fill="currentColor">
      <path d="M18.9 2H22l-6.77 7.74L23.2 22h-6.24l-4.89-6.4L6.5 22H3.34l7.24-8.28L2.8 2h6.4l4.42 5.85L18.9 2zm-1.1 18.13h1.72L7.28 3.77H5.43l12.37 16.36z" />
    </svg>
    <a v-if="link" :href="`https://x.com/${username}`" target="_blank" class="hover:underline">&#64;{{ username }}</a>
    <span v-else>&#64;{{ username }}</span>
    <svg v-if="verified" viewBox="0 0 24 24" class="w-3.5 h-3.5 text-sky-400" fill="currentColor">
      <path d="M12 2l2.4 2.16 3.2-.36.96 3.07 2.86 1.53-.96 3.07L22.4 12l-1.94 2.53.96 3.07-2.86 1.53-.96 3.07-3.2-.36L12 22l-2.4-2.16-3.2.36-.96-3.07-2.86-1.53.96-3.07L1.6 12l1.94-2.53-.96-3.07 2.86-1.53.96-3.07 3.2.36L12 2zm-1.1 13.05l5.05-5.05-1.41-1.41-3.64 3.63-1.79-1.79-1.41 1.41 3.2 3.21z" />
    </svg>
  </span>
</template>

<script setup>
defineProps({
  username: { type: String, default: "" },
  verified: { type: Boolean, default: false },
  link: { type: Boolean, default: true },
})
</script>
