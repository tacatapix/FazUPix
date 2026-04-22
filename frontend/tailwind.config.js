/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        brand: {
          50: '#f0fdf4',
          100: '#dcfce7',
          500: '#25d366', // WhatsApp green
          600: '#1da851',
          700: '#128c7e',
          800: '#075e54',
        },
      },
    },
  },
  plugins: [],
}
