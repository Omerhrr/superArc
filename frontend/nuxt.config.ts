export default defineNuxtConfig({
  compatibilityDate: "2024-11-01",
  devtools: { enabled: false },
  // SPA mode: the static build is served by the FastAPI backend, which also
  // hosts /api on the same origin (devProxy below only applies to `npm run dev`).
  ssr: false,
  modules: ["@nuxtjs/tailwindcss"],
  css: ["~/assets/css/main.css"],
  vite: {
    server: {
      // The preview gateway sends a different Host header - allow any host.
      allowedHosts: true,
    },
  },
  nitro: {
    devProxy: {
      "/api": {
        target: "http://127.0.0.1:8000/api",
        changeOrigin: true,
      },
    },
  },
  app: {
    head: {
      title: "SuperArc - Earn on the Arc Network",
      meta: [
        { name: "description", content: "Bounties, projects and grants on Arc, paid in USDC." },
      ],
    },
  },
})
