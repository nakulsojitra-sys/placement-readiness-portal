import { ArrowRight, ClipboardList, Send } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { apiRequest, portalApi } from "../lib/api";
import type { InterviewTurn } from "../lib/types";
import SectionHeading from "../components/SectionHeading";

const topics = ["Data Structures", "Database Management", "Operating Systems", "Computer Networks", "Aptitude"];

export default function InterviewPage() {
  const { token } = useAuth();
  const [type, setType] = useState<"technical" | "hr">("technical");
  const [topic, setTopic] = useState(topics[0]);
  const [turn, setTurn] = useState<InterviewTurn | null>(null);
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [startedAt, setStartedAt] = useState<number | null>(null);
  const [elapsed, setElapsed] = useState(0);
  const [finished, setFinished] = useState(false);
  useEffect(() => {
    if (!startedAt || finished) return;
    const timer = window.setInterval(() => setElapsed(Math.floor((Date.now() - startedAt) / 1000)), 1000);
    return () => window.clearInterval(timer);
  }, [startedAt, finished]);
  async function start() {
    if (!token) return;
    setBusy(true);
    setError("");
    try {
      setTurn(await portalApi.startInterview(token, type, topic));
      setAnswer("");
      setStartedAt(Date.now());
      setElapsed(0);
      setFinished(false);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to start interview"); }
    finally { setBusy(false); }
  }
  async function finish() {
    if (!token || !turn) return;
    setBusy(true);
    try {
      await apiRequest(`/interview/${turn.session_id}/finish`, { token, method: "POST" });
      setFinished(true);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to finish session"); }
    finally { setBusy(false); }
  }
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!token || !turn || !answer.trim()) return;
    setBusy(true);
    setError("");
    try {
      setTurn(await portalApi.respondInterview(token, turn.session_id, answer.trim()));
      setAnswer("");
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to score answer"); }
    finally { setBusy(false); }
  }
  return (
    <div className="space-y-6">
      <SectionHeading eyebrow="Practice / Simulation" title="Mock interview" description="Practice answering technical and behavioral questions." />
      <div className="grid gap-5 xl:grid-cols-[320px_minmax(0,1fr)]">
        <section className="surface space-y-4 p-6">
          <h3 className="section-heading">Session setup</h3>
          <div className="grid grid-cols-2 gap-2">
            {(["technical", "hr"] as const).map((mode) => <button key={mode} className={type === mode ? "primary-action" : "secondary-action"} aria-pressed={type === mode} onClick={() => setType(mode)}>{mode === "hr" ? "HR" : "Technical"}</button>)}
          </div>
          <label className="block"><span className="field-label">Topic</span>
            <select className="field" value={topic} disabled={type === "hr"} onChange={(event) => setTopic(event.target.value)}>
              {topics.map((item) => <option key={item}>{item}</option>)}
            </select>
          </label>
          <button className="primary-action w-full" disabled={busy} onClick={start}>Start session <ArrowRight size={18} /></button>
        </section>
        <section className="surface overflow-hidden">
          <div className="lab-panel flex items-center gap-3 rounded-none p-5"><ClipboardList size={22} /><h3 className="section-heading">Interview room</h3></div>
          <div className="space-y-5 p-6">
            {error && <p role="alert" className="text-red-700">{error}</p>}
            {turn && <p className="status-chip">{finished ? "Session completed" : `Session time / ${Math.floor(elapsed / 60)}:${String(elapsed % 60).padStart(2, "0")}`}</p>}
            {!turn ? <div className="py-8"><p className="eyebrow">Session ready</p><p className="mt-2 text-[#526176]">Choose a mode and start a session to receive your first question.</p></div> : <>
              <div className="rounded-xl bg-[#edf3f7] p-5"><p className="eyebrow">Interviewer</p><p className="mt-2 text-xl font-semibold">{turn.question}</p></div>
              {turn.feedback && <div className="border-l-4 border-[#198a9e] pl-4"><p className="font-semibold">Feedback {turn.score > 0 ? `/ ${Math.round(turn.score)}%` : ""}</p><p className="mt-1 text-[#526176]">{turn.feedback}</p></div>}
              {!finished && <form className="space-y-3" onSubmit={submit}>
                <label><span className="field-label">Your answer</span><textarea className="field resize-y" rows={6} value={answer} onChange={(event) => setAnswer(event.target.value)} placeholder="Write your response..." /></label>
                <button className="primary-action" disabled={busy || !answer.trim()}><Send size={17} /> Submit answer</button>
                <button type="button" className="secondary-action ml-2" disabled={busy} onClick={finish}>Finish session</button>
              </form>}
            </>}
          </div>
        </section>
      </div>
    </div>
  );
}
