import { AppShell } from "@/components/shell/AppShell";
import { Exceptions } from "@/screens/sanchay/Exceptions";
import { getExceptions } from "@/lib/api";

export default async function ExceptionsPage({
  searchParams,
}: {
  searchParams: Promise<{ tab?: string; depot?: string; page?: string; state?: string }>;
}) {
  const params = await searchParams;
  if (params.state === "s03") {
    return (
      <AppShell>
        <Exceptions
          data={{
            total: 0, page: 1, page_size: 20,
            summary: { under_30_days: 0, safety: 0, transfer_possible: 0, waiting_on_order: 0, low_confidence: 0 },
            rows: [], items_checked: 2840, checked_at: `${new Date().toISOString().slice(0, 10)}T04:40:00+00:00`,
            closest_to_reorder: [
              { pl_number: "3010 2217", description: "Composition brake block", depot_code: "WD-A", days_of_cover: 71, days_until_reorder: 9 },
              { pl_number: "3011 8359", description: "Elastomeric pad", depot_code: "WD-F", days_of_cover: 78, days_until_reorder: 14 },
              { pl_number: "3011 6615", description: "Roller bearing, cartridge type", depot_code: "WD-C", days_of_cover: 84, days_until_reorder: 20 },
            ],
          }}
          tab="all"
          depot={undefined}
        />
      </AppShell>
    );
  }
  const tab = params.tab ?? "all";
  const page = Number(params.page ?? "1") || 1;
  const data = await getExceptions({ tab, depot: params.depot, page });
  return (
    <AppShell>
      <Exceptions data={data} tab={tab} depot={params.depot} />
    </AppShell>
  );
}
