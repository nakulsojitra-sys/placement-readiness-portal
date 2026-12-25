import type { ProgressItem } from "../lib/types";

export default function ProgressBars({ items }: { items: ProgressItem[] }) {
  if (items.length === 0) {
    return <p className="text-sm text-ink/55">Ask questions or complete mock interviews to populate progress.</p>;
  }
  return (
    <div className="space-y-4">
      {items.map((item) => (
        <div key={item.topic}>
          <div className="mb-1 flex items-center justify-between gap-3 text-sm">
            <span className="font-semibold">{item.topic}</span>
            <span className="text-ink/55">{Math.round(item.completion_percent)}%</span>
          </div>
          <div className="progress-track" role="progressbar" aria-label={item.topic} aria-valuenow={item.completion_percent} aria-valuemin={0} aria-valuemax={100}>
            <div
              className="progress-fill"
              style={{ width: `${Math.min(100, Math.max(0, item.completion_percent))}%` }}
            />
          </div>
        </div>
      ))}
    </div>
  );
}
