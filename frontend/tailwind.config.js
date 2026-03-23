/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        sf: {
          black: '#0a0a0a',
          deepblue: '#1a1a6e',
          blue: '#0033aa',
          yellow: '#ffd700',
          red: '#cc0000',
          orange: '#ff6600',
          gold: '#e6b800',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        pixel: ['"Press Start 2P"', 'monospace'],
      },
      boxShadow: {
        'sf-yellow': '0 0 12px rgba(255, 215, 0, 0.5)',
        'sf-red': '0 0 12px rgba(204, 0, 0, 0.5)',
      },
      borderWidth: {
        3: '3px',
      },
    },
  },
  plugins: [],
}
