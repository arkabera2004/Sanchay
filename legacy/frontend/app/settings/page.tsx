"use client";

import { api } from "@/lib/api";
import { useApi } from "@/lib/useApi";
import { Card } from "@/components/ui/Card";
import { PanelHeader } from "@/components/ui/Panel";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { Skeleton } from "@/components/ui/Skeleton";
import { EmptyState } from "@/components/ui/EmptyState";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { WayamMark } from "@/components/brand/WayamMark";
import { AssumptionBadge } from "@/components/ui/AssumptionBadge";
import { Table, Th, Td } from "@/components/ui/DataTable";

function formatRunTime(iso: string | null): string {
  return iso ? new Date(iso).toLocaleString() : "Never run";
}

const SERVICE_LEVEL_RULE_ID: Record<string, string> = {
  vital: "service_level_vital",
  essential: "service_level_essential",
  desirable: "service_level_desirable",
};

const MODE_LABEL: Record<string, string> = {
  synthetic: "Synthetic demo",
  benchmark: "Benchmark (car-parts dataset)",
  cris: "CRIS data",
};

export default function SettingsPage() {
  const { data: settings, loading, error } = useApi(() => api.settings());
  const { data: rules } = useApi(() => api.rules());
  const { data: dataStatus } = useApi(() => api.dataStatus());
  const ruleStatus = (id: string) => rules?.find((r) => r.id === id)?.status;
  const importTables = dataStatus ? [...new Set([...Object.keys(dataStatus.rows_ok), ...Object.keys(dataStatus.rows_rejected)])] : [];

  return (
    <div className="px-4 py-6 md:p-8 space-y-4 max-w-2xl">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Settings</h1>
        <IllustrativeDataBadge />
      </div>

      {loading ? (
        <Skeleton className="h-64 w-full" />
      ) : error || !settings ? (
        <EmptyState icon="info" title="Couldn't load settings" description={error ?? ""} />
      ) : (
        <div className="space-y-4">
          <Card>
            <PanelHeader title="Service levels by criticality" />
            <div className="flex gap-6">
              {Object.entries(settings.service_level_by_criticality).map(([criticality, level]) => (
                <div key={criticality}>
                  <p className="text-label-sm text-tertiary capitalize">{criticality}</p>
                  <p className="text-display-sm font-display text-primary">{(level * 100).toFixed(0)}%</p>
                  <AssumptionBadge status={ruleStatus(SERVICE_LEVEL_RULE_ID[criticality])} />
                </div>
              ))}
            </div>
          </Card>

          <Card>
            <PanelHeader title="Policy parameters" />
            <dl className="space-y-2">
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Review period</dt>
                <dd className="flex items-center gap-2 text-body-md text-primary">
                  {settings.review_period_months} months
                  <AssumptionBadge status={ruleStatus("review_period_months")} />
                </dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Default lot size</dt>
                <dd className="text-body-md text-primary">{settings.default_lot_size}</dd>
              </div>
            </dl>
          </Card>

          <Card>
            <PanelHeader title="Feature flags" />
            <dl className="space-y-2">
              <div className="flex items-center justify-between">
                <dt className="text-body-md text-tertiary">Demand proposal write-back</dt>
                <dd>
                  <StatusBadge status={settings.demand_proposal_write_enabled ? "success" : "neutral"}>
                    {settings.demand_proposal_write_enabled ? "Enabled" : "Disabled"}
                  </StatusBadge>
                </dd>
              </div>
              <div className="flex items-center justify-between">
                <dt className="text-body-md text-tertiary">Scheduler (auto weekly/daily runs)</dt>
                <dd>
                  <StatusBadge status={settings.scheduler_enabled ? "success" : "neutral"}>
                    {settings.scheduler_enabled ? "Enabled" : "Disabled"}
                  </StatusBadge>
                </dd>
              </div>
            </dl>
          </Card>

          <Card>
            <PanelHeader title="Data import" />
            <dl className="space-y-2 mb-3">
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Mode</dt>
                <dd className="text-body-md text-primary">{dataStatus ? MODE_LABEL[dataStatus.data_mode] : "—"}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Last import</dt>
                <dd className="text-body-md text-primary">{dataStatus ? formatRunTime(dataStatus.last_import_at) : "—"}</dd>
              </div>
            </dl>
            {importTables.length > 0 && (
              <Table>
                <thead>
                  <tr>
                    <Th>Table</Th>
                    <Th>Rows ok</Th>
                    <Th>Rows rejected</Th>
                  </tr>
                </thead>
                <tbody>
                  {importTables.map((t) => (
                    <tr key={t}>
                      <Td className="text-secondary">{t}</Td>
                      <Td className="tabular-nums text-success">{dataStatus?.rows_ok[t] ?? 0}</Td>
                      <Td className="tabular-nums text-warning">{dataStatus?.rows_rejected[t] ?? 0}</Td>
                    </tr>
                  ))}
                </tbody>
              </Table>
            )}
          </Card>

          <Card>
            <PanelHeader title="Last pipeline runs" />
            <dl className="space-y-2">
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Weekly</dt>
                <dd className="text-body-md text-primary">{formatRunTime(settings.last_weekly_run_at)}</dd>
              </div>
              <div className="flex justify-between">
                <dt className="text-body-md text-tertiary">Daily</dt>
                <dd className="text-body-md text-primary">{formatRunTime(settings.last_daily_run_at)}</dd>
              </div>
            </dl>
          </Card>
        </div>
      )}

      <div className="flex items-center gap-2 pt-2 text-caption text-tertiary">
        <WayamMark size={16} />
        <span>by Wayam AI</span>
      </div>
    </div>
  );
}
