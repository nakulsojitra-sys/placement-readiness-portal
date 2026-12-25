import { RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import ProgressBars from "../components/ProgressBars";
import SectionHeading from "../components/SectionHeading";
import { useAuth } from "../context/AuthContext";
import { portalApi } from "../lib/api";
import type { Dashboard } from "../lib/types";

export default function ProgressPage() {
  const { token } = useAuth();
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");
  function load() {
    if (!token) return;
    setError("");
    portalApi.dashboard(token).then(setDashboard).catch((err) => setError(err.message));
  }
  useEffect(load, [token]);
  return (
    <div className="space-y-6">
      <SectionHeading eyebrow="Analytics / Progress" title="Learning progress" description="Review completion and confidence across your topics."
        action={<button className="secondary-action" onClick={load} aria-label="Refresh progress"><RefreshCw size={18} /></button>} />
      {error && <p role="alert" className="text-red-700">{error}</p>}
      <section className="surface p-6"><p className="eyebrow">Completion</p><h3 className="section-heading mb-6 mt-2">Topic progress</h3>
        {dashboard ? <ProgressBars items={dashboard.progress} /> : <p>Loading progress...</p>}</section>
      <section className="surface p-6"><p className="eyebrow">Assessment</p><h3 className="section-heading mt-2">Confidence by topic</h3>
        <div className="mt-4 divide-y divide-[#dbe2ec]">{dashboard?.progress.map((item) =>
          <div key={item.topic} className="flex flex-wrap justify-between gap-2 py-4">
            <span className="font-semibold">{item.topic}</span>
            <span className="text-sm text-[#526176]">{Math.round(item.confidence_score * 100)}% confidence / {item.questions_asked} questions</span>
          </div>)}</div>
      </section>
    </div>
  );
}
