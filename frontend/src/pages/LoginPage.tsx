import { Activity, ArrowRight, GraduationCap } from "lucide-react";
import { FormEvent, useState } from "react";
import { Navigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function LoginPage() {
  const { user, login, register } = useAuth();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [fullName, setFullName] = useState("Demo Student");
  const [email, setEmail] = useState("student@demo.com");
  const [password, setPassword] = useState("password123");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  if (user) return <Navigate to="/" replace />;

  async function submit(event: FormEvent) {
    event.preventDefault();
    setError("");
    setBusy(true);
    try {
      if (mode === "login") await login(email, password);
      else await register(fullName, email, password);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Authentication failed");
    } finally { setBusy(false); }
  }

  return (
    <main className="workspace grid min-h-screen lg:grid-cols-2">
      <section className="lab-panel flex flex-col justify-between gap-10 rounded-none p-8 sm:p-12 lg:min-h-screen lg:p-16">
        <div className="flex items-center gap-3"><span className="brand-mark"><GraduationCap size={24} /></span>
          <span className="text-xl font-bold">Readiness Lab</span></div>
        <div className="max-w-lg">
          <p className="eyebrow">Placement preparation</p>
          <h1 className="mt-4 text-4xl font-bold sm:text-6xl">Build confidence for your next interview.</h1>
          <p className="mt-5 text-lg text-[#c0d0e0]">Study your academic resources, practice with AI and follow your readiness over time.</p>
          <div className="mt-8 flex items-center gap-3 text-[#42d6e7]"><Activity size={22} /> Learning workspace</div>
        </div>
        <p className="text-sm text-[#a7b9cf]">Placement Readiness Portal</p>
      </section>
      <section className="flex items-center justify-center p-6 sm:p-12">
        <div className="w-full max-w-md">
          <p className="eyebrow">Account access</p>
          <h2 className="page-title mt-2">{mode === "login" ? "Welcome back" : "Create your account"}</h2>
          <div className="mt-6 grid grid-cols-2 gap-2">
            {(["login", "register"] as const).map((item) => <button key={item} type="button"
              className="secondary-action capitalize" aria-pressed={mode === item} onClick={() => setMode(item)}>{item}</button>)}
          </div>
          <form onSubmit={submit} className="mt-6 space-y-4">
            {mode === "register" && <label><span className="field-label">Full name</span><input className="field" value={fullName} onChange={(event) => setFullName(event.target.value)} required /></label>}
            <label className="block"><span className="field-label">Email</span><input className="field" type="email" autoComplete="email" value={email} onChange={(event) => setEmail(event.target.value)} required /></label>
            <label className="block"><span className="field-label">Password</span><input className="field" type="password" autoComplete={mode === "login" ? "current-password" : "new-password"} value={password} onChange={(event) => setPassword(event.target.value)} required /></label>
            {error && <p role="alert" className="text-red-700">{error}</p>}
            <button disabled={busy} className="primary-action w-full">{busy ? "Please wait..." : mode === "login" ? "Sign in" : "Create account"} <ArrowRight size={18} /></button>
          </form>
          <div className="surface mt-6 p-4 text-sm text-[#526176]">
            <p className="font-semibold text-[#182338]">Demo accounts</p>
            <p>Student: student@demo.com</p><p>Admin: admin@demo.com</p><p>Password: password123</p>
          </div>
        </div>
      </section>
    </main>
  );
}
