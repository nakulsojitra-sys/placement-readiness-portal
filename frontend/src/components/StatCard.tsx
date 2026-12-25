import type { LucideIcon } from "lucide-react";

export default function StatCard({
  label,
  value,
  icon: Icon,
  accent
}: {
  label: string;
  value: string;
  icon: LucideIcon;
  accent: string;
}) {
  return (
    <div className="rounded-lg border border-ink/10 bg-white p-5 shadow-sm">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-ink/60">{label}</p>
        <div className={`grid h-9 w-9 place-items-center rounded-lg ${accent}`}>
          <Icon size={18} />
        </div>
      </div>
      <p className="mt-4 text-3xl font-bold">{value}</p>
    </div>
  );
}
