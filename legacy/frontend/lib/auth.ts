const AUTH_STORAGE_KEY = "sanchay.auth.email";

/** Demo-only auth: any non-empty email/password combination logs in — no
 * real backend auth exists for this project. Session persists in
 * localStorage until "Log out" is used. */
export function isLoggedIn(): boolean {
  try {
    return !!localStorage.getItem(AUTH_STORAGE_KEY);
  } catch {
    return false;
  }
}

export function getLoggedInEmail(): string | null {
  try {
    return localStorage.getItem(AUTH_STORAGE_KEY);
  } catch {
    return null;
  }
}

export function login(email: string): void {
  try {
    localStorage.setItem(AUTH_STORAGE_KEY, email);
  } catch {
    // ignore — demo session only
  }
}

export function logout(): void {
  try {
    localStorage.removeItem(AUTH_STORAGE_KEY);
  } catch {
    // ignore
  }
}
