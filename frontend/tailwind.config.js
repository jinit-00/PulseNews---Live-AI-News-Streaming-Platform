/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        serif: ['Newsreader', 'Georgia', 'Source Serif 4', 'serif'],
        display: ['Playfair Display', 'serif'],
        sans: ['Inter', 'sans-serif'],
      },
      colors: {
        beige: {
          50: '#fcfbfa',
          100: '#f7f4eb',
          200: '#efe9da',
          300: '#e4dcd0',
          400: '#d6cbba',
          500: '#c5b7a2',
          600: '#aa9880',
          700: '#877561',
          800: '#675849',
          900: '#42372d',
          950: '#261f18',
        },
        editorial: {
          ink: '#111827',
          charcoal: '#1f2937',
          burgundy: '#7c2d12',
          gold: '#b45309',
          paper: '#f7f4eb',
          card: '#fcfbfa',
          border: '#e4dcd0',
        }
      }
    },
  },
  plugins: [],
}
