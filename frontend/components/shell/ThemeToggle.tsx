"use client";

import { useState } from "react";
import { IconButton } from "@/components/ui/IconButton";
import { applyTheme, getStoredTheme, type Theme } from "@/lib/theme";

export function ThemeToggle() {
  // layout.tsx (Server Component) already set <html>'s class from the same
  // cookie, so this lazy initializer reads the identical value — no
  // hydration mismatch.
  const [theme, setTheme] = useState<Theme>(() => getStoredTheme());

  function toggle() {
    const next: Theme = theme === "dark" ? "light" : "dark";
    setTheme(next);
    applyTheme(next);
  }

  return (
    <IconButton
      icon={theme === "dark" ? "sun" : "moon"}
      label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
      variant="ghost"
      onClick={toggle}
    />
  );
}
