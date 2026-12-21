import Link from "next/link";

export default function NotFound() {
  return (
    <div className="flex items-center justify-center h-screen w-screen">
      <div className="card p-6 max-w-md flex flex-col gap-3 text-center">
        <h1 className="font-semibold text-[15px]">Not found</h1>
        <p className="text-[13px] text-body">That item, proposal or page doesn&apos;t exist.</p>
        <Link href="/" className="btn-primary self-center">
          Back to Home
        </Link>
      </div>
    </div>
  );
}
