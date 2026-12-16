"use client";

import { createContext, useCallback, useContext, useRef, useState, type ReactNode } from "react";
import { AppIcon } from "./AppIcon";

type ToastTone = "success" | "critical" | "info";

interface ToastItem {
  id: number;
  tone: ToastTone;
  message: string;
}

const toneClasses: Record<ToastTone, string> = {
  success: "bg-status-success text-status-content",
  critical: "bg-status-critical text-status-content",
  info: "bg-status-info text-status-content",
};

const toneIcon: Record<ToastTone, "check" | "exceptions" | "info"> = {
  success: "check",
  critical: "exceptions",
  info: "info",
};

const ToastContext = createContext<((message: string, tone?: ToastTone) => void) | null>(null);

export function ToastProvider({ children }: { children: ReactNode }) {
  const [toasts, setToasts] = useState<ToastItem[]>([]);
  const nextId = useRef(0);

  const showToast = useCallback((message: string, tone: ToastTone = "info") => {
    const id = nextId.current++;
    setToasts((prev) => [...prev, { id, tone, message }]);
    setTimeout(() => setToasts((prev) => prev.filter((t) => t.id !== id)), 4000);
  }, []);

  return (
    <ToastContext.Provider value={showToast}>
      {children}
      <div className="fixed bottom-4 right-4 z-50 flex flex-col gap-2 md:bottom-4">
        {toasts.map((t) => (
          <div key={t.id} className={`flex items-center gap-2 rounded-lg px-3 py-2 text-label-md shadow-lg ${toneClasses[t.tone]}`}>
            <AppIcon name={toneIcon[t.tone]} size="sm" />
            {t.message}
          </div>
        ))}
      </div>
    </ToastContext.Provider>
  );
}

export function useToast() {
  const ctx = useContext(ToastContext);
  if (!ctx) throw new Error("useToast must be used within a ToastProvider");
  return ctx;
}
