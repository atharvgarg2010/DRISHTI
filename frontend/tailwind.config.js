/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        drishti: {
          50: '#eef2ff',
          100: '#e0e7ff',
          200: '#c7d2fe',
          300: '#a5b4fc',
          400: '#818cf8',
          500: '#4f46e5',
          600: '#4338ca',
          700: '#3730a3',
          800: '#312e81',
          900: '#1e1b4b',
        },
        accent: {
          400: '#22d3ee',
          500: '#06b6d4',
          600: '#0891b2',
        },
        dark: {
          50: '#f1f5f9',
          100: '#e2e8f0',
          200: '#94a3b8',
          300: '#64748b',
          400: '#475569',
          500: '#1e293b',
          600: '#0f172a',
          700: '#080812',
          800: '#05050a',
          900: '#020205',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', '-apple-system', 'sans-serif'],
      },
      animation: {
        'float': 'float 6s ease-in-out infinite',
        'pulse-glow': 'pulseGlow 3s ease-in-out infinite',
        'slide-up': 'slideUp 0.6s cubic-bezier(0.16,1,0.3,1) forwards',
        'fade-in': 'fadeIn 0.8s ease-out forwards',
        'spin-slow': 'spin 30s linear infinite',
      },
      keyframes: {
        float: { '0%,100%':{transform:'translateY(0px)'},'50%':{transform:'translateY(-16px)'} },
        pulseGlow: { '0%,100%':{opacity:'0.5',filter:'brightness(1)'},'50%':{opacity:'1',filter:'brightness(1.3)'} },
        slideUp: { '0%':{opacity:'0',transform:'translateY(40px) scale(0.98)'},'100%':{opacity:'1',transform:'translateY(0) scale(1)'} },
        fadeIn: { '0%':{opacity:'0'},'100%':{opacity:'1'} },
      },
    },
  },
  plugins: [],
}
