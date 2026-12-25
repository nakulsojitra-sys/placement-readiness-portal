import { lazy, Suspense } from "react";
import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/Layout";
import ProtectedRoute from "./components/ProtectedRoute";
import LoginPage from "./pages/LoginPage";

const AdminPage = lazy(() => import("./pages/AdminPage"));
const ChatPage = lazy(() => import("./pages/ChatPage"));
const DashboardPage = lazy(() => import("./pages/DashboardPage"));
const InterviewPage = lazy(() => import("./pages/InterviewPage"));
const ProgressPage = lazy(() => import("./pages/ProgressPage"));
const ResourcesPage = lazy(() => import("./pages/ResourcesPage"));
const LearningPage = lazy(() => import("./pages/LearningPage"));

function PageLoader() {
  return <div className="rounded-lg border border-ink/10 bg-white p-5 text-sm text-ink/60">Loading...</div>;
}

export default function App() {
  return (
    <Suspense fallback={<PageLoader />}>
      <Routes>
        <Route path="/login" element={<LoginPage />} />
        <Route
          path="/"
          element={
            <ProtectedRoute>
              <Layout />
            </ProtectedRoute>
          }
        >
          <Route index element={<DashboardPage />} />
          <Route path="chat" element={<ChatPage />} />
          <Route path="resources" element={<ResourcesPage />} />
          <Route path="progress" element={<ProgressPage />} />
          <Route path="learning" element={<LearningPage />} />
          <Route path="interview" element={<InterviewPage />} />
          <Route path="admin" element={<AdminPage />} />
        </Route>
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </Suspense>
  );
}
