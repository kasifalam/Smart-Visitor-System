/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: {
          blue: "#2563eb",
          blueDark: "#1d4ed8",
          gray: "#f3f4f6",
        },
      },
    },
  },
  plugins: [],
}
