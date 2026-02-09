const { resolve } = require("path");

const cssVar = (name) => `var(--${name})`;

const sharedColors = {
  background: cssVar("background"),
  foreground: cssVar("foreground"),
  card: cssVar("card"),
  "card-foreground": cssVar("card-foreground"),
  popover: cssVar("popover"),
  "popover-foreground": cssVar("popover-foreground"),
  primary: cssVar("primary"),
  "primary-foreground": cssVar("primary-foreground"),
  secondary: cssVar("secondary"),
  "secondary-foreground": cssVar("secondary-foreground"),
  muted: cssVar("muted"),
  "muted-foreground": cssVar("muted-foreground"),
  accent: cssVar("accent"),
  "accent-foreground": cssVar("accent-foreground"),
  destructive: cssVar("destructive"),
  "destructive-foreground": cssVar("destructive-foreground"),
  border: cssVar("border"),
  input: cssVar("input"),
  ring: cssVar("ring"),
  "chart-1": cssVar("chart-1"),
  "chart-2": cssVar("chart-2"),
  "chart-3": cssVar("chart-3"),
  "chart-4": cssVar("chart-4"),
  "chart-5": cssVar("chart-5"),
  sidebar: cssVar("sidebar"),
  "sidebar-foreground": cssVar("sidebar-foreground"),
  "sidebar-primary": cssVar("sidebar-primary"),
  "sidebar-primary-foreground": cssVar("sidebar-primary-foreground"),
  "sidebar-accent": cssVar("sidebar-accent"),
  "sidebar-accent-foreground": cssVar("sidebar-accent-foreground"),
  "sidebar-border": cssVar("sidebar-border"),
  "sidebar-ring": cssVar("sidebar-ring"),
};

const chartColors = {
  1: cssVar("chart-1"),
  2: cssVar("chart-2"),
  3: cssVar("chart-3"),
  4: cssVar("chart-4"),
  5: cssVar("chart-5"),
};

module.exports = {
  darkMode: ["class"],
  content: [
    "./renderer/src/**/*.{js,jsx,ts,tsx}",
    "./renderer/src/components/**/*.{js,jsx,ts,tsx}",
    resolve(__dirname, "../Shared/**/*.css"),
  ],
  theme: {
    extend: {
      colors: {
        ...sharedColors,
        chart: chartColors,
      },
      fontFamily: {
        sans: cssVar("font-sans"),
        serif: cssVar("font-serif"),
        mono: cssVar("font-mono"),
      },
      borderRadius: {
        sm: "calc(var(--radius) - 4px)",
        base: cssVar("radius"),
        lg: "calc(var(--radius) + 4px)",
      },
      boxShadow: {
        base: `0px ${cssVar("shadow-y")} ${cssVar("shadow-blur")} ${cssVar("shadow-spread")} rgba(${cssVar("shadow-color")}, ${cssVar("shadow-opacity")})`,
      },
    },
  },
  plugins: [require("tailwindcss-animate")],
};