const THEME_COOKIE = "sanchay-theme";
export type Theme = "dark" | "light";

/** Server-side (layout.tsx): read the theme cookie's raw value. */
export function parseThemeCookie(value: string | undefined): Theme {
  return value === "light" ? "light" : "dark";
}

/** Client-side: read the theme cookie via document.cookie (not httpOnly —
 * needs to be both server- and client-readable). */
export function getStoredTheme(): Theme {
  try {
    const match = document.cookie.match(/(?:^|; )sanchay-theme=([^;]*)/);
    return match?.[1] === "light" ? "light" : "dark";
  } catch {
    return "dark";
  }
}

export function applyTheme(theme: Theme): void {
  document.documentElement.classList.toggle("light", theme === "light");
  try {
    document.cookie = `${THEME_COOKIE}=${theme}; path=/; max-age=31536000; samesite=lax`;
  } catch {
    // ignore — per-viewer convenience only
  }
}
