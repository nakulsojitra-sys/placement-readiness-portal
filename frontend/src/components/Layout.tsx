import { Activity, BarChart3, BookOpen, Bot, ClipboardList, GraduationCap, LayoutDashboard, LogOut, Upload, ListChecks } from "lucide-react";
import { useState } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import NotificationBell from "./NotificationBell";

const navigation = [
  { to: "/", label: "Overview", icon: LayoutDashboard },
  { to: "/chat", label: "AI workspace", icon: Bot },
  { to: "/interview", label: "Mock interview", icon: ClipboardList },
  { to: "/progress", label: "Progress", icon: BarChart3 },
  { to: "/learning", label: "Study plan & quizzes", icon: ListChecks },
  { to: "/resources", label: "Resource library", icon: BookOpen }
];

export default function Layout() {
  const { user, logout } = useAuth();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const items = user?.role === "admin" ? [...navigation, { to: "/admin", label: "Admin studio", icon: Upload }] : navigation;
  const current = items.find((item) => item.to === location.pathname)?.label ?? "Workspace";
  return (
    <div className="workspace">
      <aside className={`sidebar fixed inset-y-0 left-0 z-30 flex w-64 flex-col p-5 lg:flex ${menuOpen ? "flex" : "hidden"}`}>
        <div className="flex items-center gap-3">
          <span className="brand-mark"><GraduationCap size={24} /></span>
          <div><p className="text-xs font-semibold uppercase tracking-widest text-[#a7b9cf]">Placement</p>
            <h1 className="text-xl font-bold leading-tight">Readiness Lab</h1></div>
        </div>
        <p className="mt-10 px-3 text-xs font-semibold uppercase tracking-widest text-[#92a4bc]">Workspace</p>
        <nav className="mt-3 space-y-1" aria-label="Main navigation">
          {items.map(({ to, label, icon: Icon }) => (
            <NavLink key={to} to={to} end={to === "/"} onClick={() => setMenuOpen(false)}
              className={({ isActive }) => `nav-link ${isActive ? "active" : ""}`}>
              <Icon size={19} />{label}
            </NavLink>
          ))}
        </nav>
        <div className="mt-auto border-t border-white/15 pt-5">
          <p className="truncate font-semibold">{user?.full_name}</p>
          <p className="text-sm capitalize text-[#a7b9cf]">{user?.role} workspace</p>
          <button onClick={logout} className="mt-4 flex items-center gap-2 text-sm text-[#b8c7da] hover:text-white">
            <LogOut size={16} /> Sign out
          </button>
        </div>
        <button className="mt-4 text-left text-sm lg:hidden" onClick={() => setMenuOpen(false)}>Close menu</button>
      </aside>
      {menuOpen && <button aria-label="Close navigation" className="fixed inset-0 z-20 bg-black/40 lg:hidden" onClick={() => setMenuOpen(false)} />}
      <div className="lg:ml-64">
        <header className="workspace-header sticky top-0 z-10 px-4 py-3 backdrop-blur sm:px-8">
          <div className="mx-auto flex max-w-7xl items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <button className="secondary-action lg:hidden" onClick={() => setMenuOpen(true)} aria-label="Open navigation">Menu</button>
              <Activity size={18} className="hidden text-[#386776] sm:block" />
              <span className="text-sm font-semibold">{current}</span>
            </div>
            <NotificationBell />
          </div>
        </header>
        <main className="mx-auto max-w-7xl px-4 py-7 sm:px-8 sm:py-9">
          <div className="page-enter" key={location.pathname}><Outlet /></div>
        </main>
      </div>
    </div>
  );
}
