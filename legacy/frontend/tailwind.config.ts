import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}", "./lib/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        // Surfaces — bg-*
        page: "var(--surface-page-background)",
        container: "var(--surface-container)",
        raised: "var(--surface-raised)",
        "raised-2": "var(--surface-raised-x2)",
        action: "var(--surface-action)",
        "scroll-bar": "var(--surface-scroll-bar)",

        // Text — text-*
        primary: "var(--text-primary)",
        secondary: "var(--text-secondary)",
        tertiary: "var(--text-tertiary)",
        quaternary: "var(--text-quaternary)",
        "on-color": "var(--text-on-color)",

        // Icon — text-icon-*
        "icon-primary": "var(--icon-primary)",
        "icon-secondary": "var(--icon-secondary)",
        "icon-tertiary": "var(--icon-tertiary)",
        "icon-quaternary": "var(--icon-quaternary)",
        "icon-on-color": "var(--icon-on-color)",

        // Strokes — border-*
        default: "var(--stroke-default)",
        active: "var(--stroke-active)",
        muted: "var(--stroke-muted)",
        disabled: "var(--stroke-disabled)",
        "stroke-on-color": "var(--stroke-on-color)",

        // Feedback — text-success / text-info / text-warning / text-error
        success: "var(--feedback-success-content)",
        info: "var(--feedback-info-content)",
        warning: "var(--feedback-warning-content)",
        error: "var(--feedback-error-content)",
        neutral: "var(--feedback-neutral-content)",

        // Status pills (solid fills) — bg-status-* with text-status-content
        "status-critical": "var(--status-critical)",
        "status-warning": "var(--status-warning)",
        "status-success": "var(--status-success)",
        "status-info": "var(--status-info)",
        "status-pending": "var(--status-pending)",
        "status-neutral": "var(--status-neutral)",
        "status-content": "var(--status-content)",
      },
      fontFamily: {
        sans: ["Geist", "Arial", "Helvetica", "sans-serif"],
        display: ["Michroma", "Geist", "sans-serif"],
      },
    },
  },
  plugins: [],
};

export default config;
