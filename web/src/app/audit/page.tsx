import { AppShell } from "@/components/shell/AppShell";
import { AuditLog } from "@/screens/sanchay/AuditLog";
import { getAudit } from "@/lib/api";

export default async function AuditPage() {
  const entries = await getAudit();
  return (
    <AppShell>
      <AuditLog entries={entries} />
    </AppShell>
  );
}
