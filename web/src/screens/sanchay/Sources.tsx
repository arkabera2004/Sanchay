import type { SourcesOut } from "@/lib/api";
import { Chip } from "@/components/ui/Chip";
import { TestConnectionButton } from "@/components/sanchay/SourceCardActions";
import { ExtractNowButton } from "@/components/sanchay/ExtractNowButton";
import { AppIcon, type IconName } from "@/components/ui/icons";
import { formatExtractDate } from "@/lib/format";
import { formatDecisionTime } from "@/lib/time";

const SOURCE_ICON: Record<string, { icon: IconName; tileClass: string }> = {
  imms: { icon: "source-imms", tileClass: "source-tile-imms" },
  udm: { icon: "source-udm", tileClass: "source-tile-udm" },
  ireps: { icon: "source-ireps", tileClass: "source-tile-ireps" },
};

export function Sources({ data }: { data: SourcesOut }) {
  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="ts-title">Data sources</h1>
          <p className="text-body mt-1">Sanchay reads nightly extracts. It never touches the live transaction tables and writes nothing back in phase 1.</p>
        </div>
        <div className="flex items-center gap-2">
          <Chip tone="pass">Read only</Chip>
          <ExtractNowButton />
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4">
        {data.sources.map((s) => (
          <div key={s.key} className="card p-4 flex flex-col gap-2">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <span className={`w-9 h-9 shrink-0 rounded-lg flex items-center justify-center ${SOURCE_ICON[s.key]?.tileClass ?? "source-tile-imms"}`}>
                  <AppIcon name={SOURCE_ICON[s.key]?.icon ?? "source-imms"} />
                </span>
                <span className="font-semibold ts-body">{s.name}</span>
              </div>
              <Chip tone={s.connected ? "pass" : "fail"}>{s.connected ? "Connected" : "Not connected"}</Chip>
            </div>
            <p className="ts-small text-muted">{s.description}</p>
            <dl className="flex flex-col gap-1 ts-body mt-1">
              <div className="flex justify-between">
                <dt className="text-muted">Last extract</dt>
                <dd>{formatExtractDate(s.last_extract)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Rows read</dt>
                <dd>{s.rows_read != null ? s.rows_read.toLocaleString("en-IN") : "-"}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-muted">Method</dt>
                <dd>{s.method}</dd>
              </div>
            </dl>
            <TestConnectionButton sourceKey={s.key} />
          </div>
        ))}
      </div>

      <div>
        <h2 className="ts-section font-semibold mb-3">Linked tools</h2>
        <div className="grid grid-cols-3 gap-4">
          {data.linked_tools.map((t) => (
            <div key={t.name} className="card p-4 flex items-center justify-between">
              <div>
                <div className="flex items-center gap-2">
                  <span className="font-semibold ts-body">{t.name}</span>
                  <Chip tone="violet">{t.linked ? "Linked" : "Not linked"}</Chip>
                </div>
                <p className="ts-small text-muted mt-1">{t.description}</p>
              </div>
              {/* No settings page exists yet (R-UI-10.02) - shown, not a dead link */}
              <span className="ts-small text-action">Settings</span>
            </div>
          ))}
        </div>
      </div>

      <div className="card p-5">
        <h2 className="ts-section font-semibold mb-3">Extract history</h2>
        <table className="w-full ts-body">
          <thead>
            <tr className="ts-table-header text-muted text-left">
              <th className="py-2 px-2 font-semibold">Time</th>
              <th className="py-2 px-2 font-semibold">Source</th>
              <th className="py-2 px-2 font-semibold text-right">Rows</th>
              <th className="py-2 px-2 font-semibold text-right">Duration</th>
              <th className="py-2 px-2 font-semibold">Result</th>
              <th className="py-2 px-2 font-semibold">Note</th>
            </tr>
          </thead>
          <tbody>
            {data.extract_history.map((h, i) => (
              <tr key={i} className="border-t border-line">
                <td className="py-2.5 px-2">{formatDecisionTime(h.ts)}</td>
                <td className="py-2.5 px-2">{h.source}</td>
                <td className="py-2.5 px-2 text-right">{h.rows.toLocaleString("en-IN")}</td>
                <td className="py-2.5 px-2 text-right">{h.duration_sec.toFixed(0)}s</td>
                <td className="py-2.5 px-2">
                  <Chip tone={h.result === "Done" ? "pass" : "fail"}>{h.result}</Chip>
                </td>
                <td className="py-2.5 px-2 text-muted">{h.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
