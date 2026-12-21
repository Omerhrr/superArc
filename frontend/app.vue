<template>
  <NuxtLayout>
    <NuxtPage />
  </NuxtLayout>
</template>

<script setup>
const { init } = useAuth()
onMounted(() => init())
</script>
