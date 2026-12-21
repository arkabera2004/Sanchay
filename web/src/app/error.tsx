"use client";

export default function Error({ error, reset }: { error: Error & { digest?: string }; reset: () => void }) {
  return (
    <div className="flex items-center justify-center h-screen w-screen">
      <div className="card p-6 max-w-md flex flex-col gap-3">
        <h1 className="font-semibold text-[15px] text-fail">Something went wrong</h1>
        <p className="text-[13px] text-body">{error.message || "The page couldn't load. Try again, or check Data sources if this keeps happening."}</p>
        <button className="btn-primary self-start" onClick={reset}>
          Retry
        </button>
      </div>
    </div>
  );
}
