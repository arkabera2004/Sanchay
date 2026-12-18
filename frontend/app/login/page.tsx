"use client";

import { useEffect, useState, type FormEvent } from "react";
import { useRouter } from "next/navigation";
import { WayamMark } from "@/components/brand/WayamMark";
import { Button } from "@/components/ui/Button";
import { ThemeToggle } from "@/components/shell/ThemeToggle";
import { isLoggedIn, login } from "@/lib/auth";

const inputClass =
  "w-full h-10 px-3 rounded-lg bg-action text-body-md text-primary outline-none border border-transparent focus-visible:border-active";

export default function LoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (isLoggedIn()) router.replace("/");
  }, [router]);

  function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (!email.trim() || !password.trim()) {
      setError("Enter an email and password to continue.");
      return;
    }
    // Demo-only auth — any non-empty email/password combination logs in.
    login(email.trim());
    router.push("/");
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-page px-4">
      <div className="absolute top-4 right-4">
        <ThemeToggle />
      </div>
      <div className="w-full max-w-sm space-y-6">
        <div className="flex flex-col items-center gap-3 text-center">
          <WayamMark size={40} />
          <div>
            <h1 className="text-display-sm font-display text-primary">Sanchay</h1>
            <p className="text-caption text-tertiary mt-1">CRIS Procurement Intelligence · by Wayam AI</p>
          </div>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 rounded-xl border border-muted bg-raised p-6">
          <label className="block space-y-1">
            <span className="text-label-sm text-secondary">Email</span>
            <input
              type="email"
              autoComplete="email"
              placeholder="you@example.com"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className={inputClass}
            />
          </label>
          <label className="block space-y-1">
            <span className="text-label-sm text-secondary">Password</span>
            <input
              type="password"
              autoComplete="current-password"
              placeholder="••••••••"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className={inputClass}
            />
          </label>
          {error && <p className="text-caption text-error">{error}</p>}
          <Button type="submit" variant="primary" className="w-full">
            Log in
          </Button>
          <p className="text-caption text-tertiary text-center">
            Demo build — any email and password will work.
          </p>
        </form>
      </div>
    </div>
  );
}
