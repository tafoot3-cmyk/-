import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./src/app/**/*.{ts,tsx}",
    "./src/components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        positive: "#16a34a",
        negative: "#dc2626",
      },
    },
  },
  plugins: [],
};

export default config;
