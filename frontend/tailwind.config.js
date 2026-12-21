/** @type {import('tailwindcss').Config} */
export default {
  content: [],
  theme: {
    extend: {
      colors: {
        ink: {
          DEFAULT: "#0A0B0D",
          surface: "#111316",
          raised: "#171A1F",
          border: "#22262D",
        },
        lime: {
          neon: "#BFFF3C",
          soft: "#D9FF7E",
          dim: "rgba(191,255,60,0.12)",
        },
        muted: "#98A0AA",
        faint: "#6B7280",
      },
      fontFamily: {
        sans: ["Inter", "ui-sans-serif", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "ui-monospace", "monospace"],
      },
      borderRadius: {
        xl2: "1rem",
      },
    },
  },
}
