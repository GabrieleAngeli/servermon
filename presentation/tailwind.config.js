/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js,ts}'],
  theme: {
    extend: {
      fontFamily: {
        mono: ['Consolas', 'Monaco', 'Cascadia Code', 'monospace']
      },
      colors: {
        surface: {
          900: '#0a0f14',
          800: '#0f1923',
          700: '#162030',
          600: '#1e2d3d',
          500: '#243548'
        },
        accent: {
          primary: '#29b6f6',
          success: '#4caf50',
          warning: '#ff9800',
          danger: '#f44336',
          purple: '#ab47bc'
        }
      }
    }
  },
  plugins: []
}
