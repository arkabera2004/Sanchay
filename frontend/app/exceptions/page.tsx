import { ExceptionQueue } from "@/components/exceptions/ExceptionQueue";
import { IllustrativeDataBadge } from "@/components/ui/IllustrativeDataBadge";

export default function ExceptionsPage() {
  return (
    <div className="px-4 py-6 md:p-8 space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-display-page font-display text-primary">Exceptions</h1>
        <IllustrativeDataBadge />
      </div>

      <ExceptionQueue />
    </div>
  );
}
