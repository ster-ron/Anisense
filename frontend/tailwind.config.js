/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#14171C",      // near-black indigo-charcoal, like a late-night watch session
        paper: "#F1ECE0",    // parchment, journal-page warmth
        jade: "#2F6F4E",     // primary action — deep jade green
        lantern: "#D98E3C",  // warm amber highlight — favorites, streaks
        rose: "#B5495B",     // rating / emotional-note accent
        muted: "#736C5F",
        line: "#DDD5C2",
      },
      fontFamily: {
        display: ["'Shippori Mincho'", "serif"],
        body: ["'Zen Kaku Gothic New'", "sans-serif"],
      },
    },
  },
  plugins: [],
}
