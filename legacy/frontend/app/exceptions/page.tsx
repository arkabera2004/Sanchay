import { ExceptionQueue } from "@/components/exceptions/ExceptionQueue";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";
import { AppIcon } from "@/components/ui/AppIcon";
import { api } from "@/lib/api";

export default function ExceptionsPage() {
  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between flex-wrap gap-2">
        <h1 className="text-display-page font-display text-primary">Exceptions</h1>
        <div className="flex items-center gap-2">
          <a
            href={api.exceptionsCsvUrl()}
            download
            className="inline-flex items-center justify-center gap-2 rounded-lg h-8 px-3 text-label-sm font-medium bg-action text-primary hover:bg-raised transition-colors duration-150 whitespace-nowrap"
          >
            <AppIcon name="download" size="sm" />
            Export CSV
          </a>
          <IllustrativeDataBadge />
        </div>
      </div>

      <ExceptionQueue />
    </div>
  );
}
