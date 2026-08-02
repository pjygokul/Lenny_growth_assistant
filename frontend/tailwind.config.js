/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        studio: "#12140F",
        panel: "#1B1E16",
        paper: "#F4F2EA",
        muted: "#8B9080",
        accent: "#8FD14F",
        accentDim: "#4F6B34",
        line: "#2A2E22",
      },
      fontFamily: {
        display: ["'Fraunces'", "serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
    },
  },
  plugins: [require("@tailwindcss/typography")],
};
