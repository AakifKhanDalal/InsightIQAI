/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#070b14",
          900: "#0b1120",
          800: "#111a2e",
          700: "#1a2642",
        },
        brand: {
          blue: "#3b82f6",
          violet: "#8b5cf6",
        },
      },
    },
  },
  plugins: [],
};