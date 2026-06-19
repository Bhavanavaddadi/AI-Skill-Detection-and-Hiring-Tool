/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ink: {
          950: '#FFFFFF',
          900: '#F9FAFB',
          800: '#F3F4F6',
          750: '#EFF0F2',
          700: '#E5E7EB',
          650: '#D1D5DB',
          600: '#9CA3AF',
          500: '#6B7280',
          400: '#4B5563',
          300: '#374151',
          200: '#1F2937',
          100: '#111111',
        },
        gold: {
          50:  '#EFF6FF',
          100: '#DBEAFE',
          200: '#BFDBFE',
          300: '#93C5FD',
          400: '#2563EB',
          500: '#1D4ED8',
          600: '#1E40AF',
        },
        neon: {
          cyan:   '#0EA5E9',
          violet: '#7C3AED',
          green:  '#059669',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      boxShadow: {
        'glow':        '0 4px 14px rgba(0,0,0,0.1)',
        'glow-sm':     '0 2px 8px rgba(0,0,0,0.08)',
        'glow-lg':     '0 8px 30px rgba(0,0,0,0.12)',
        'glow-cyan':   '0 4px 12px rgba(14,165,233,0.25)',
        'glow-violet': '0 4px 12px rgba(124,58,237,0.2)',
        'card':        '0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04)',
      },
      backgroundImage: {
        'gradient-radial': 'radial-gradient(var(--tw-gradient-stops))',
      },
    },
  },
  plugins: [],
}
