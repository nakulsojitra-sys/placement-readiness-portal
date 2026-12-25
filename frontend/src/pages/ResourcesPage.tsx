import { FileText, RefreshCw } from "lucide-react";
import { useEffect, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { portalApi } from "../lib/api";
import type { Resource } from "../lib/types";
import SectionHeading from "../components/SectionHeading";

export default function ResourcesPage() {
  const { token } = useAuth();
  const [resources, setResources] = useState<Resource[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  function load() {
    if (!token) return;
    setLoading(true);
    setError("");
    portalApi.resources(token).then(setResources).catch((err) => setError(err.message)).finally(() => setLoading(false));
  }
  useEffect(load, [token]);
  return (
    <div className="space-y-6">
      <SectionHeading eyebrow="Learning / Library" title="Resource library" description="Browse the academic material available to the study assistant."
        action={<button className="secondary-action" onClick={load} aria-label="Refresh resources"><RefreshCw size={18} /></button>} />
      {error && <p role="alert" className="text-red-700">{error}</p>}
      {loading ? <p>Loading resources...</p> : !resources.length ? <p className="surface p-6">No resources have been indexed yet.</p> :
        <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">{resources.map((resource) =>
          <article key={resource.id} className="surface p-6">
            <span className="metric-icon"><FileText size={21} /></span>
            <p className="eyebrow mt-5">{resource.subject}</p>
            <h3 className="section-heading mt-2">{resource.title}</h3>
            <p className="mt-1 break-all text-sm text-[#526176]">{resource.original_filename}</p>
            <div className="mt-5 flex flex-wrap items-center justify-between gap-2 border-t border-[#dbe2ec] pt-4">
              <span className="status-chip">{resource.status}</span><span className="text-sm text-[#526176]">{resource.chunk_count} chunks</span>
            </div>
          </article>)}</div>}
    </div>
  );
}
