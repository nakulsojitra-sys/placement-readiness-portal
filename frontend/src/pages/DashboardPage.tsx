import { ArrowRight, BookOpenCheck, Bot, ClipboardList, FileText, Target } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import ProgressBars from "../components/ProgressBars";
import SectionHeading from "../components/SectionHeading";
import { useAuth } from "../context/AuthContext";
import { portalApi } from "../lib/api";
import type { Dashboard } from "../lib/types";

export default function DashboardPage() {
  const { token, user } = useAuth();
  const [dashboard, setDashboard] = useState<Dashboard | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    if (!token) return;
    portalApi.dashboard(token).then(setDashboard).catch((err) => setError(err.message));
  }, [token]);
  if (error) return <p role="alert">{error}</p>;
  if (!dashboard) return <p>Loading readiness data...</p>;
  const score = Math.min(100, Math.max(0, dashboard.readiness_score));
  const metrics = [
    { label: "Topics completed", value: `${dashboard.completed_topics}/${dashboard.total_topics}`, icon: BookOpenCheck },
    { label: "Recent resources", value: dashboard.recent_resources.length, icon: FileText },
    { label: "Focus topics", value: dashboard.weak_topics.length, icon: Target }
  ];
  return (
    <div className="space-y-7">
      <SectionHeading eyebrow="Student workspace / Overview" title={`Welcome, ${user?.full_name.split(" ")[0] ?? "student"}`}
        description="Your placement preparation at a glance." />
      <section className="lab-panel flex flex-col items-start justify-between gap-8 p-6 sm:p-9 md:flex-row md:items-center">
        <div className="relative max-w-xl">
          <p className="eyebrow">Readiness assessment</p>
          <h3 className="mt-3 text-3xl font-bold sm:text-4xl">Your preparation profile</h3>
          <p className="mt-3 max-w-md text-[#c0d0e0]">Track your learning and build confidence with targeted practice.</p>
          <div className="mt-6 flex flex-wrap gap-3">
            <Link to="/chat" className="primary-action"><Bot size={18} /> Ask AI workspace</Link>
            <Link to="/interview" className="inline-flex items-center gap-2 rounded-lg border border-white/30 px-4 py-2 font-semibold hover:bg-white/10"><ClipboardList size={18} /> Practice interview</Link>
          </div>
        </div>
        <div className="relative mx-auto grid h-36 w-36 shrink-0 place-items-center rounded-full"
          style={{ background: `conic-gradient(var(--lime) ${score}%, #34445a 0)` }}>
          <div className="grid h-[116px] w-[116px] place-content-center rounded-full bg-[#142033] text-center">
            <span className="text-3xl font-bold text-[#c5f458]">{score}%</span>
            <span className="text-xs text-[#c0d0e0]">Readiness</span>
          </div>
        </div>
      </section>
      <div className="grid gap-4 sm:grid-cols-3">
        {metrics.map(({ label, value, icon: Icon }) => (
          <div key={label} className="surface flex items-center gap-4 p-5">
            <span className="metric-icon"><Icon size={20} /></span>
            <div><p className="text-sm text-[#526176]">{label}</p><p className="text-2xl font-bold">{value}</p></div>
          </div>
        ))}
      </div>
      <div className="grid gap-5 xl:grid-cols-[1.4fr_1fr]">
        <section className="surface p-6">
          <p className="eyebrow">Learning activity</p>
          <h3 className="section-heading mb-6 mt-2">Topic progress</h3>
          <ProgressBars items={dashboard.progress} />
        </section>
        <section className="surface p-6">
          <p className="eyebrow">Recommended focus</p>
          <h3 className="section-heading mb-4 mt-2">Areas to strengthen</h3>
          {dashboard.weak_topics.length ? dashboard.weak_topics.map((item) => (
            <div key={item.topic} className="flex items-center justify-between gap-3 border-t border-[#dbe2ec] py-3">
              <span className="font-semibold">{item.topic}</span>
              <span className="text-sm text-[#526176]">{Math.round(item.confidence_score * 100)}% confidence</span>
            </div>
          )) : <p className="text-[#526176]">Complete a practice session to see your focus areas.</p>}
          <Link to="/progress" className="mt-3 inline-flex items-center gap-2 font-semibold text-[#176378]">View progress <ArrowRight size={16} /></Link>
        </section>
      </div>
    </div>
  );
}
