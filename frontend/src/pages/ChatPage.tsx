import { Bot, Send, FileText } from "lucide-react";
import { FormEvent, useState } from "react";
import { useAuth } from "../context/AuthContext";
import { streamChat } from "../lib/api";
import type { Source } from "../lib/types";
import SectionHeading from "../components/SectionHeading";

type Message = { role: "student" | "assistant"; content: string; sources?: Source[] };
const prompts = ["What are the four conditions for deadlock?", "Compare TCP and UDP.", "Explain database normalization."];

export default function ChatPage() {
  const { token } = useAuth();
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState<Message[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!token || !question.trim() || busy) return;
    const asked = question.trim();
    setMessages((current) => [...current, { role: "student", content: asked }, { role: "assistant", content: "" }]);
    setQuestion("");
    setBusy(true);
    setError("");
    try {
      await streamChat(token, asked, {
        onSources: (sources) => setMessages((current) => current.map((message, index) => index === current.length - 1 ? { ...message, sources } : message)),
        onToken: (part) => setMessages((current) => current.map((message, index) => index === current.length - 1 ? { ...message, content: message.content + part } : message)),
        onDone: () => setBusy(false)
      });
    } catch (err) { setError(err instanceof Error ? err.message : "Chat failed"); }
    finally { setBusy(false); }
  }
  const assistantMessages = messages.filter((message) => message.role === "assistant");
  const sources = assistantMessages[assistantMessages.length - 1]?.sources ?? [];
  return (
    <div className="space-y-6">
      <SectionHeading eyebrow="Learning tools / AI" title="AI workspace" description="Ask questions using your indexed academic resources." />
      <div className="grid gap-5 xl:grid-cols-[minmax(0,1fr)_300px]">
        <section className="surface flex min-h-[520px] flex-col overflow-hidden">
          <div className="lab-panel flex items-center gap-3 rounded-none p-5"><Bot size={24} /><h3 className="section-heading">Study assistant</h3></div>
          <div className="flex-1 space-y-4 p-5" aria-live="polite">
            {!messages.length && <div className="space-y-4"><h3 className="section-heading">What would you like to study?</h3>
              <p className="text-[#526176]">Choose a question to get started, or write your own.</p>
              {prompts.map((prompt) => <button key={prompt} className="secondary-action block text-left" onClick={() => setQuestion(prompt)}>{prompt}</button>)}</div>}
            {messages.map((message, index) => <div key={index} className={message.role === "student" ? "ml-auto max-w-[90%] rounded-xl bg-[#d9f4f5] p-4" : "max-w-[95%] rounded-xl bg-[#f1f4f8] p-4"}>
              <p className="eyebrow mb-2">{message.role === "student" ? "You" : "Study assistant"}</p>
              <p className="whitespace-pre-wrap leading-7">{message.content || (busy ? "Thinking..." : "No response received.")}</p>
            </div>)}
          </div>
          <form className="border-t border-[#dbe2ec] p-4" onSubmit={submit}>
            {error && <p role="alert" className="mb-2 text-red-700">{error}</p>}
            <div className="flex items-end gap-2"><textarea className="field min-w-0 flex-1 resize-y" aria-label="Your question" placeholder="Ask about your notes..." value={question} onChange={(event) => setQuestion(event.target.value)} rows={2} />
              <button className="primary-action" disabled={busy || !question.trim()} aria-label="Send question"><Send size={19} /></button></div>
          </form>
        </section>
        <aside className="surface p-5"><p className="eyebrow">Evidence</p><h3 className="section-heading mt-2">Sources</h3>
          {!sources.length ? <p className="mt-4 text-[#526176]">Sources for the latest answer appear here.</p> : sources.map((source) => <div key={source.chunk_id} className="mt-4 border-t border-[#dbe2ec] pt-4">
            <FileText size={18} className="text-[#176378]" /><p className="mt-2 font-semibold">{source.title}</p>
            <p className="text-sm text-[#526176]">{source.topic} {source.page_number ? ` / Page ${source.page_number}` : ""}</p>
            <p className="mt-2 text-sm text-[#526176]">{source.preview}</p>
          </div>)}
        </aside>
      </div>
    </div>
  );
}
