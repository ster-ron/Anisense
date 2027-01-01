/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#14171C",      // near-black indigo-charcoal, like a late-night watch session
        paper: "#F1ECE0",    // parchment, journal-page warmth
        jade: "#2F6F4E",     // primary action — deep jade green
        sage: "#8CC7A4",     // jade, lightened for text on dark
        lantern: "#D98E3C",  // warm amber highlight — favorites, streaks
        rose: "#E58C9A",     // rating / emotional-note accent
        muted: "#A8A195",    // secondary text on the dark background
        line: "#343945",     // borders on the dark background
      },
      fontFamily: {
        display: ["'Shippori Mincho'", "serif"],
        body: ["'Zen Kaku Gothic New'", "sans-serif"],
      },
    },
  },
  plugins: [],
}
