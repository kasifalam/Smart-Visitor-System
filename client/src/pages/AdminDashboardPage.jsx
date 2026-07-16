import { useEffect, useState } from "react";
import { signOut } from "../firebase";
import { useNavigate } from "react-router-dom";
import { getVisitors, getVisitLogs, deleteVisitor } from "../services/api";
import realtimeService from "../services/realtimeService";
import { Users, UserCheck, CalendarClock, Search, Trash2, LogOut, UserCircle2 } from "lucide-react";

export default function AdminDashboardPage() {
  const navigate = useNavigate();
  const [visitors, setVisitors] = useState([]);
  const [logs, setLogs] = useState([]);
  const [search, setSearch] = useState("");
  const [selectedVisitor, setSelectedVisitor] = useState(null);
  const [loading, setLoading] = useState(true);

  const loadData = async (searchTerm = "") => {
    setLoading(true);
    try {
      const [visitorsRes, logsRes] = await Promise.all([getVisitors(searchTerm), getVisitLogs()]);
      setVisitors(visitorsRes.data);
      setLogs(logsRes.data);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Subscribe to real-time updates
    const unsubscribeVisitors = realtimeService.subscribeToVisitors((updatedVisitors) => {
      setVisitors(updatedVisitors);
      setLoading(false);
    });

    const unsubscribeLogs = realtimeService.subscribeToLogs((updatedLogs) => {
      setLogs(updatedLogs);
    });

    // Cleanup subscriptions on unmount
    return () => {
      unsubscribeVisitors();
      unsubscribeLogs();
    };
  }, []);

  const handleSearch = (e) => {
    e.preventDefault();
    loadData(search);
  };

  const handleDelete = async (visitorId) => {
    if (!confirm("Delete this visitor record? This cannot be undone.")) return;
    await deleteVisitor(visitorId);
    loadData(search);
    setSelectedVisitor(null);
  };

  const handleLogout = async () => {
    await signOut();
    navigate("/admin/login");
  };

  const today = new Date().toDateString();
  const todaysVisitors = visitors.filter(
    (v) => new Date(v.registration_datetime).toDateString() === today
  ).length;
  const insideCount = logs.filter((l) => l.status === "inside").length;

  return (
    <div className="max-w-6xl mx-auto px-6 py-10 fade-in">
      <div className="flex items-center justify-between mb-8">
        <h1 className="text-2xl font-semibold text-gray-900">Admin Dashboard</h1>
        <button onClick={handleLogout} className="btn-secondary flex items-center gap-2 text-sm">
          <LogOut className="w-4 h-4" /> Logout
        </button>
      </div>

      {/* Stats */}
      <div className="grid sm:grid-cols-3 gap-6 mb-10">
        <StatCard icon={Users} label="Total Visitors" value={visitors.length} />
        <StatCard icon={UserCheck} label="Visitors Inside" value={insideCount} />
        <StatCard icon={CalendarClock} label="Today's Visitors" value={todaysVisitors} />
      </div>

      {/* Search */}
      <form onSubmit={handleSearch} className="flex gap-3 mb-6">
        <input
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          placeholder="Search by name or email..."
          className="input-field max-w-sm"
        />
        <button type="submit" className="btn-secondary flex items-center gap-2">
          <Search className="w-4 h-4" /> Search
        </button>
      </form>

      {/* Visitors table */}
      <div className="card overflow-x-auto">
        <h2 className="font-semibold text-gray-900 mb-4">Recent Registrations</h2>
        {loading ? (
          <p className="text-gray-500 text-sm">Loading...</p>
        ) : (
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-gray-500 border-b border-gray-100">
                <th className="py-2 pr-4 w-12">Photo</th>
                <th className="py-2 pr-4">Name</th>
                <th className="py-2 pr-4">Email</th>
                <th className="py-2 pr-4">Purpose</th>
                <th className="py-2 pr-4">Registered</th>
                <th className="py-2 pr-4"></th>
              </tr>
            </thead>
            <tbody>
              {visitors.map((v) => (
                <tr key={v.visitor_id} className="border-b border-gray-50 hover:bg-gray-50">
                  <td className="py-2 pr-4">
                    <VisitorAvatar src={v.face_image_url} name={v.name} size="sm" />
                  </td>
                  <td className="py-2 pr-4 font-medium text-gray-900">{v.name}</td>
                  <td className="py-2 pr-4 text-gray-500">{v.email}</td>
                  <td className="py-2 pr-4 text-gray-500">{v.purpose}</td>
                  <td className="py-2 pr-4 text-gray-500">
                    {new Date(v.registration_datetime).toLocaleString()}
                  </td>
                  <td className="py-2 pr-4 flex gap-3">
                    <button
                      onClick={() => setSelectedVisitor(v)}
                      className="text-blue-600 hover:underline"
                    >
                      View
                    </button>
                    <button
                      onClick={() => handleDelete(v.visitor_id)}
                      className="text-red-500 hover:underline flex items-center gap-1"
                    >
                      <Trash2 className="w-3.5 h-3.5" /> Delete
                    </button>
                  </td>
                </tr>
              ))}
              {visitors.length === 0 && (
                <tr>
                  <td colSpan={6} className="py-6 text-center text-gray-400">
                    No visitors found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        )}
      </div>

      {/* Visitor details modal */}
      {selectedVisitor && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center px-6 z-50">
          <div className="card max-w-sm w-full">
            <h3 className="font-semibold text-gray-900 mb-4">Visitor Details</h3>
            <VisitorAvatar
              src={selectedVisitor.face_image_url}
              name={selectedVisitor.name}
              size="lg"
              className="mb-4 mx-auto block"
            />
            <DetailRow label="Name" value={selectedVisitor.name} />
            <DetailRow label="Email" value={selectedVisitor.email} />
            <DetailRow label="Phone" value={selectedVisitor.phone} />
            <DetailRow label="Purpose" value={selectedVisitor.purpose} />
            <DetailRow label="Person to Meet" value={selectedVisitor.person_to_meet} />
            <DetailRow label="Visitor ID" value={selectedVisitor.visitor_id} />
            <button
              onClick={() => setSelectedVisitor(null)}
              className="btn-primary w-full mt-4"
            >
              Close
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function StatCard({ icon: Icon, label, value }) {
  return (
    <div className="card flex items-center gap-4">
      <div className="w-12 h-12 rounded-xl bg-blue-50 flex items-center justify-center">
        <Icon className="w-6 h-6 text-blue-600" />
      </div>
      <div>
        <p className="text-2xl font-semibold text-gray-900">{value}</p>
        <p className="text-sm text-gray-500">{label}</p>
      </div>
    </div>
  );
}

function DetailRow({ label, value }) {
  return (
    <div className="flex justify-between text-sm border-b border-gray-100 py-1.5">
      <span className="text-gray-500">{label}</span>
      <span className="font-medium text-gray-900">{value}</span>
    </div>
  );
}

/**
 * VisitorAvatar
 * Displays the visitor's photo from Firebase Storage.
 * Falls back to an icon placeholder when the URL is absent or the image fails to load.
 *
 * Props:
 *   src       – Firebase Storage download URL (may be null/undefined)
 *   name      – visitor's full name (used as alt text)
 *   size      – "sm" (table row, 32×32) | "lg" (modal, 96×96)
 *   className – extra CSS classes forwarded to the wrapper <div>
 */
function VisitorAvatar({ src, name, size = "sm", className = "" }) {
  const [errored, setErrored] = useState(false);

  const isLg = size === "lg";
  const outerCls = isLg
    ? "w-24 h-24 rounded-xl overflow-hidden bg-gray-100 flex items-center justify-center flex-shrink-0"
    : "w-8 h-8 rounded-lg overflow-hidden bg-gray-100 flex items-center justify-center flex-shrink-0";
  const iconCls = isLg ? "w-12 h-12 text-gray-400" : "w-5 h-5 text-gray-400";
  const imgCls = isLg
    ? "w-24 h-24 object-cover"
    : "w-8 h-8 object-cover";

  const showFallback = !src || errored;

  return (
    <div className={`${outerCls} ${className}`}>
      {showFallback ? (
        <UserCircle2 className={iconCls} />
      ) : (
        <img
          src={src}
          alt={name || "Visitor photo"}
          className={imgCls}
          onError={() => setErrored(true)}
          referrerPolicy="no-referrer"
        />
      )}
    </div>
  );
}
