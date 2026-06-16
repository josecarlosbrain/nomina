import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        // Latin-modernist warm palette
        cream: {
          50: "#FBF8F2",
          100: "#F4EFE6",
          200: "#EBE3D2",
          300: "#D9CFC0",
        },
        ink: {
          900: "#1A1410",
          800: "#2A211B",
          700: "#3D3128",
          500: "#6B5A4D",
          400: "#8C7B6D",
        },
        terracotta: {
          50: "#FDF2EC",
          100: "#FBE2D3",
          400: "#E37C42",
          500: "#D9602A",
          600: "#C2410C",
          700: "#9A3309",
        },
        jade: {
          400: "#22A06B",
          500: "#15803D",
          600: "#0F5F2D",
        },
        ochre: {
          400: "#E0A92B",
          500: "#C58A0E",
        },
      },
      fontFamily: {
        display: ["var(--font-fraunces)", "Georgia", "serif"],
        sans: ["var(--font-jakarta)", "ui-sans-serif", "system-ui"],
        mono: ["var(--font-jetbrains)", "ui-monospace", "monospace"],
      },
      boxShadow: {
        paper: "0 1px 0 rgba(26,20,16,0.04), 0 2px 8px rgba(26,20,16,0.06)",
        lift: "0 6px 24px rgba(26,20,16,0.12)",
        ink: "0 1px 0 #1A1410",
      },
      letterSpacing: {
        tightest: "-0.04em",
      },
    },
  },
  plugins: [],
};
export default config;
