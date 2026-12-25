import { FormEvent, useEffect, useState } from "react";
import SectionHeading from "../components/SectionHeading";
import { useAuth } from "../context/AuthContext";
import { apiRequest } from "../lib/api";

type Question = { id: number; question: string; options: string[] };
type Result = { correct: number; total: number; results: { id: number; correct: boolean; correct_choice: number; explanation: string }[] };
type PlanDay = { day: number; topic: string; accuracy: number | null; activity: string };
type History = { quizzes: { topic: string; correct: number; total: number; created_at: string }[]; interviews: { id: number; topic: string; type: string; score: number; created_at: string }[] };

export default function LearningPage() {
  const { token } = useAuth();
  const [topics, setTopics] = useState<string[]>([]);
  const [topic, setTopic] = useState("");
  const [questions, setQuestions] = useState<Question[]>([]);
  const [answers, setAnswers] = useState<Record<number, number>>({});
  const [result, setResult] = useState<Result | null>(null);
  const [plan, setPlan] = useState<PlanDay[]>([]);
  const [history, setHistory] = useState<History | null>(null);
  const [review, setReview] = useState<{ topic: string; score: number; transcript: { role: string; content: string }[] } | null>(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [exercises, setExercises] = useState<{ id: number; title: string; prompt: string }[]>([]);
  const [exerciseId, setExerciseId] = useState<number>(0);
  const [codeAnswer, setCodeAnswer] = useState("");
  const [codeResult, setCodeResult] = useState<{ correct: boolean; explanation: string; answer: string } | null>(null);

  useEffect(() => {
    if (!token) return;
    apiRequest<string[]>("/learning/topics", { token }).then(setTopics).catch((err) => setError(err.message));
    apiRequest<PlanDay[]>("/learning/plan", { token }).then(setPlan).catch((err) => setError(err.message));
    apiRequest<History>("/learning/history", { token }).then(setHistory).catch((err) => setError(err.message));
    apiRequest<typeof exercises>("/learning/coding", { token }).then(setExercises).catch((err) => setError(err.message));
  }, [token]);

  async function startQuiz() {
    if (!token || !topic) return;
    setError("");
    setBusy(true);
    try {
      setQuestions(await apiRequest<Question[]>(`/learning/quiz/${encodeURIComponent(topic)}`, { token }));
      setAnswers({});
      setResult(null);
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to load quiz"); }
    finally { setBusy(false); }
  }

  async function submit(event: FormEvent) {
    event.preventDefault();
    if (!token) return;
    setBusy(true);
    setError("");
    try {
      setResult(await apiRequest<Result>("/learning/quiz", { token, method: "POST", body: JSON.stringify({ topic, answers }) }));
      setPlan(await apiRequest<PlanDay[]>("/learning/plan", { token }));
      setHistory(await apiRequest<History>("/learning/history", { token }));
    } catch (err) { setError(err instanceof Error ? err.message : "Unable to submit quiz"); }
    finally { setBusy(false); }
  }

  return <div className="space-y-6">
    <SectionHeading eyebrow="Practice / Study plan" title="Personalized learning" description="Assess your knowledge and follow a weekly study plan." />
    {error && <p role="alert" className="text-red-700">{error}</p>}
    <section className="surface p-6">
      <h3 className="section-heading">Coding practice</h3>
      <p className="mt-2 text-[#526176]">Solve a short problem and check its output.</p>
      <select className="field mt-4" aria-label="Coding exercise" value={exerciseId} onChange={(event) => {
        setExerciseId(Number(event.target.value)); setCodeResult(null); setCodeAnswer("");
      }}>{exercises.map((exercise) => <option key={exercise.id} value={exercise.id}>{exercise.title}</option>)}</select>
      <p className="mt-3 font-semibold">{exercises.find((exercise) => exercise.id === exerciseId)?.prompt}</p>
      <form className="mt-3 flex flex-wrap gap-3" onSubmit={async (event) => {
        event.preventDefault();
        if (!token) return;
        try {
          setCodeResult(await apiRequest("/learning/coding/check", {
            token, method: "POST", body: JSON.stringify({ exercise_id: exerciseId, answer: codeAnswer })
          }));
        } catch (err) { setError(err instanceof Error ? err.message : "Unable to check answer"); }
      }}>
        <input className="field max-w-xs" aria-label="Expected output" value={codeAnswer} onChange={(event) => setCodeAnswer(event.target.value)} required />
        <button className="primary-action" disabled={!codeAnswer.trim()}>Check output</button>
      </form>
      {codeResult && <p role="status" className="mt-3">{codeResult.correct ? "Correct." : `Expected ${codeResult.answer}.`} {codeResult.explanation}</p>}
    </section>
    <section className="surface p-6">
      <h3 className="section-heading">Topic quiz</h3>
      <div className="mt-4 flex flex-wrap gap-3">
        <select className="field max-w-sm" aria-label="Quiz topic" value={topic} onChange={(event) => { setTopic(event.target.value); setQuestions([]); setResult(null); }}>
          <option value="">Select a topic</option>{topics.map((item) => <option key={item}>{item}</option>)}
        </select>
        <button className="primary-action" disabled={!topic || busy} onClick={startQuiz}>Start quiz</button>
      </div>
      {questions.length > 0 && <form className="mt-6 space-y-5" onSubmit={submit}>
        {questions.map((question, index) => <fieldset key={question.id} disabled={!!result}>
          <legend className="font-semibold">{index + 1}. {question.question}</legend>
          <div className="mt-2 grid gap-2 sm:grid-cols-2">{question.options.map((option, choice) =>
            <label key={option} className="flex items-center gap-2 rounded-lg border border-[#dbe2ec] p-3">
              <input type="radio" name={String(question.id)} required checked={answers[question.id] === choice}
                onChange={() => setAnswers((current) => ({ ...current, [question.id]: choice }))} />{option}
            </label>)}</div>
          {result && <p className="mt-2 text-sm text-[#526176]">{result.results.find((item) => item.id === question.id)?.explanation}</p>}
        </fieldset>)}
        {result ? <p role="status" className="status-chip">Score {result.correct}/{result.total}</p> :
          <button className="primary-action" disabled={busy || Object.keys(answers).length !== questions.length}>Check answers</button>}
      </form>}
    </section>
    <section className="surface p-6"><h3 className="section-heading">Weekly study plan</h3>
      <div className="mt-4 divide-y divide-[#dbe2ec]">{plan.map((day) => <div key={day.day} className="flex gap-4 py-3">
        <span className="eyebrow shrink-0">Day {day.day}</span><div><p className="font-semibold">{day.topic}</p>
          <p className="text-sm text-[#526176]">{day.activity} {day.accuracy !== null && `· ${Math.round(day.accuracy * 100)}% accuracy`}</p></div>
      </div>)}</div>
    </section>
    <section className="surface p-6"><h3 className="section-heading">Practice history</h3>
      {!history || (!history.quizzes.length && !history.interviews.length) ? <p className="mt-3 text-[#526176]">Complete a quiz or interview to see your history.</p> :
        <div className="mt-3 space-y-2">
          {history.quizzes.map((item, index) => <p key={`quiz-${index}`}>{item.topic} · Quiz {item.correct}/{item.total}</p>)}
          {history.interviews.map((item) => <div key={item.id} className="flex flex-wrap items-center gap-3">
            <span>{item.topic} · {item.type} interview · {item.score}%</span>
            <button className="secondary-action" onClick={async () => {
              try { setReview(await apiRequest(`/interview/${item.id}/review`, { token })); }
              catch (err) { setError(err instanceof Error ? err.message : "Unable to load review"); }
            }}>Review</button>
          </div>)}
        </div>}
      {review && <div className="mt-4 border-t border-[#dbe2ec] pt-4">
        <h4 className="font-semibold">{review.topic} · {review.score}%</h4>
        {review.transcript.map((entry, index) => <p key={index} className="mt-2"><strong className="capitalize">{entry.role}</strong> {entry.content}</p>)}
        <button className="secondary-action mt-3" onClick={() => setReview(null)}>Close review</button>
      </div>}
    </section>
  </div>;
}
