import { AppShell } from "@/components/shell/AppShell";
import { StubPage } from "@/components/shell/StubPage";

export default function Page() {
  return (
    <AppShell>
      <StubPage title="Forecast accuracy" />
    </AppShell>
  );
}
