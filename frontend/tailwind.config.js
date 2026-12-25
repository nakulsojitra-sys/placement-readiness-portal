/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#17201d",
        moss: "#2f6f5e",
        mint: "#d8f3e6",
        coral: "#ef765f",
        amberline: "#f3bd54"
      },
      boxShadow: {
        soft: "0 14px 40px rgba(23, 32, 29, 0.08)"
      }
    }
  },
  plugins: []
};
