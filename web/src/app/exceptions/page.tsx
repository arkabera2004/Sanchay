import { AppShell } from "@/components/shell/AppShell";
import { Exceptions } from "@/screens/sanchay/Exceptions";
import { getExceptions } from "@/lib/api";

export default async function ExceptionsPage({
  searchParams,
}: {
  searchParams: Promise<{ tab?: string; depot?: string; state?: string }>;
}) {
  const params = await searchParams;
  if (params.state === "s03") {
    return (
      <AppShell>
        <Exceptions
          data={{ total: 0, page: 1, page_size: 20, summary: { under_30_days: 0, safety: 0, transfer_possible: 0, waiting_on_order: 0, low_confidence: 0 }, rows: [] }}
          tab="all"
        />
      </AppShell>
    );
  }
  const tab = params.tab ?? "all";
  const data = await getExceptions({ tab, depot: params.depot });
  return (
    <AppShell>
      <Exceptions data={data} tab={tab} />
    </AppShell>
  );
}
