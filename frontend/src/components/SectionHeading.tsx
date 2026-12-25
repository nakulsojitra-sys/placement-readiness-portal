import type { ReactNode } from "react";

export default function SectionHeading({ eyebrow, title, description, action }: {
  eyebrow: string; title: string; description?: string; action?: ReactNode;
}) {
  return (
    <div className="flex flex-wrap items-end justify-between gap-4">
      <div>
        <p className="eyebrow mb-2">{eyebrow}</p>
        <h2 className="page-title">{title}</h2>
        {description && <p className="page-intro">{description}</p>}
      </div>
      {action}
    </div>
  );
}
