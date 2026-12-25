import { Bell } from "lucide-react";
import { useEffect, useState } from "react";
import { WS_BASE_URL } from "../lib/api";
import { useAuth } from "../context/AuthContext";

type Notification = {
  event: string;
  payload: { message?: string; title?: string; chunks?: number };
};

export default function NotificationBell() {
  const { token } = useAuth();
  const [items, setItems] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    if (!token) return;
    const socket = new WebSocket(`${WS_BASE_URL}/notifications/ws?token=${token}`);
    socket.onmessage = (event) => {
      const data = JSON.parse(event.data) as Notification;
      setItems((current) => [data, ...current].slice(0, 6));
    };
    return () => socket.close();
  }, [token]);

  return (
    <div className="relative">
      <button
        onClick={() => setOpen((value) => !value)}
        className="relative grid h-10 w-10 place-items-center rounded-lg border border-ink/10 bg-white shadow-sm hover:border-moss/40"
        aria-label="Notifications"
      >
        <Bell size={18} />
        {items.length > 0 && <span className="absolute right-2 top-2 h-2 w-2 rounded-full bg-coral" />}
      </button>
      {open && (
        <div className="absolute right-0 mt-2 w-80 rounded-lg border border-ink/10 bg-white p-2 shadow-soft">
          {items.length === 0 ? (
            <p className="px-2 py-3 text-sm text-ink/55">No notifications yet.</p>
          ) : (
            items.map((item, index) => (
              <div key={`${item.event}-${index}`} className="rounded-lg px-3 py-2 hover:bg-ink/5">
                <p className="text-sm font-semibold">{item.payload.title ?? item.event}</p>
                <p className="text-xs text-ink/60">
                  {item.payload.message ?? (item.payload.chunks ? `${item.payload.chunks} chunks indexed` : item.event)}
                </p>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
}
