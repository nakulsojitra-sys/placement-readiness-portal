import { CheckCircle2, RefreshCw, Trash2, UploadCloud } from "lucide-react";
import { FormEvent, useEffect, useState } from "react";
import { Navigate } from "react-router-dom";
import SectionHeading from "../components/SectionHeading";
import { useAuth } from "../context/AuthContext";
import { apiRequest, portalApi } from "../lib/api";
import type { Resource } from "../lib/types";

export default function AdminPage() {
  const { token, user } = useAuth();
  const [title, setTitle] = useState("Placement Syllabus");
  const [subject, setSubject] = useState("Placement Preparation");
  const [file, setFile] = useState<File | null>(null);
  const [uploaded, setUploaded] = useState<Resource | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [faculty, setFaculty] = useState<{ students: number; recent_attempts: number; topics: { topic: string; attempts: number; accuracy: number }[] } | null>(null);
  const [resources, setResources] = useState<Resource[]>([]);
  const [deleteId, setDeleteId] = useState<number | null>(null);
  useEffect(() => {
    if (token && user?.role === "admin") {
      apiRequest<typeof faculty>("/learning/faculty", { token }).then(setFaculty).catch((err) => setError(err.message));
      portalApi.resources(token).then(setResources).catch((err) => setError(err.message));
    }
  }, [token, user?.role]);
  if (user?.role !== "admin") return <Navigate to="/" replace />;
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!token || !file) return;
    setBusy(true);
    setError("");
    setUploaded(null);
    const form = new FormData();
    form.append("title", title);
    form.append("subject", subject);
    form.append("file", file);
    try {
      setUploaded(await portalApi.uploadResource(token, form));
      setResources(await portalApi.resources(token));
    }
    catch (err) { setError(err instanceof Error ? err.message : "Upload failed"); }
    finally { setBusy(false); }
  }
  async function removeResource(id: number) {
    if (!token) return;
    try {
      await apiRequest(`/resources/${id}`, { token, method: "DELETE" });
      setResources((current) => current.filter((resource) => resource.id !== id));
      setDeleteId(null);
      setUploaded(null);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to remove resource"); }
  }
  async function reindexResource(id: number) {
    if (!token) return;
    setBusy(true);
    try {
      const updated = await apiRequest<Resource>(`/resources/${id}/reindex`, { token, method: "POST" });
      setResources((current) => current.map((resource) => resource.id === id ? updated : resource));
      setUploaded(updated);
    } catch (err) { setError(err instanceof Error ? err.message : "Reindexing failed"); }
    finally { setBusy(false); }
  }
  return (
    <div className="space-y-6">
      <SectionHeading eyebrow="Administration / Resources" title="Admin studio" description="Add academic material to the searchable resource library." />
      {faculty && <section className="surface p-6">
        <h3 className="section-heading">Faculty overview</h3>
        <p className="mt-2 text-[#526176]">{faculty.students} students · {faculty.recent_attempts} quiz attempts in 30 days</p>
        {faculty.topics.map((item) => <div key={item.topic} className="mt-3 flex flex-wrap justify-between border-t border-[#dbe2ec] pt-3">
          <span>{item.topic}</span><span>{item.accuracy}% accuracy · {item.attempts} attempts</span>
        </div>)}
      </section>}
      <section className="surface p-6">
        <h3 className="section-heading">Manage indexed resources</h3>
        <p className="mt-2 text-sm text-[#526176]">To replace a document, remove it and upload the updated version.</p>
        {resources.map((resource) => <div key={resource.id} className="mt-3 flex flex-wrap items-center justify-between gap-3 border-t border-[#dbe2ec] pt-3">
          <span>{resource.title}</span>
          {deleteId === resource.id ? <div className="flex gap-2">
            <button className="secondary-action" onClick={() => setDeleteId(null)}>Cancel</button>
            <button className="secondary-action text-red-700" onClick={() => removeResource(resource.id)}>Confirm removal</button>
          </div> : <div className="flex gap-2">
            <button className="secondary-action" disabled={busy} aria-label={`Reindex ${resource.title}`} onClick={() => reindexResource(resource.id)}><RefreshCw size={16} /></button>
            <button className="secondary-action" aria-label={`Remove ${resource.title}`} onClick={() => setDeleteId(resource.id)}><Trash2 size={16} /></button>
          </div>}
        </div>)}
      </section>
      <div className="grid gap-5 xl:grid-cols-2">
        <section className="surface p-6">
          <h3 className="section-heading">Upload a resource</h3>
          <form className="mt-5 space-y-4" onSubmit={submit}>
            <label className="block"><span className="field-label">Title</span><input className="field" value={title} onChange={(event) => setTitle(event.target.value)} required /></label>
            <label className="block"><span className="field-label">Subject</span><input className="field" value={subject} onChange={(event) => setSubject(event.target.value)} required /></label>
            <label className="block"><span className="field-label">PDF, TXT or Markdown</span><input className="field" type="file" accept=".pdf,.txt,.md" onChange={(event) => setFile(event.target.files?.[0] ?? null)} required /></label>
            <button className="primary-action w-full" disabled={busy}><UploadCloud size={18} /> {busy ? "Indexing..." : "Upload and index"}</button>
            {error && <p role="alert" className="text-red-700">{error}</p>}
          </form>
        </section>
        <section className="lab-panel p-6">
          <p className="eyebrow">Resource processing</p>
          <h3 className="section-heading mt-2">Indexing pipeline</h3>
          <ol className="mt-5 space-y-3">{["Receive file", "Extract text", "Split into chunks", "Generate embeddings", "Store searchable vectors"].map((step, index) =>
            <li key={step} className="flex items-center gap-3 border-t border-white/15 pt-3"><span className="text-sm font-semibold text-[#42d6e7]">0{index + 1}</span>{step}</li>)}</ol>
          {uploaded && <p role="status" className="mt-5 flex items-center gap-2 text-[#c5f458]"><CheckCircle2 size={18} /> {uploaded.title} indexed with {uploaded.chunk_count} chunks.</p>}
        </section>
      </div>
    </div>
  );
}
