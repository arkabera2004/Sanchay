import type { AuditEntry } from "@/lib/api";
import { formatDecisionTime } from "@/lib/time";

export function AuditLog({ entries }: { entries: AuditEntry[] }) {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="ts-title">Audit log</h1>
        <p className="text-body mt-1">Every decision, policy change, extract and undo, in a hash-chained sequence.</p>
      </div>
      <div className="card overflow-hidden">
        <table className="w-full ts-body">
          <thead>
            <tr className="bg-surface ts-table-header text-muted text-left">
              <th className="px-4 h-9 font-semibold">Time</th>
              <th className="px-4 h-9 font-semibold">Actor</th>
              <th className="px-4 h-9 font-semibold">Action</th>
              <th className="px-4 h-9 font-semibold">Entity</th>
            </tr>
          </thead>
          <tbody>
            {[...entries].reverse().slice(0, 200).map((e) => (
              <tr key={e.id} className="border-t border-line">
                <td className="px-4 py-2 text-muted">{formatDecisionTime(e.ts)}</td>
                <td className="px-4 py-2">{e.actor}</td>
                <td className="px-4 py-2">{e.action}</td>
                <td className="px-4 py-2 text-muted">
                  {e.entity_type}/{e.entity_id}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <p className="ts-small text-muted">Showing {Math.min(200, entries.length)} of {entries.length}</p>
    </div>
  );
}
