import { Link, useLocation, Navigate } from "react-router-dom";
import { CheckCircle2, Mail } from "lucide-react";

export default function RegistrationSuccessPage() {
  const { state } = useLocation();

  if (!state) {
    return <Navigate to="/register" replace />;
  }

  const { visitor_id, name, registration_datetime } = state;

  return (
    <div className="max-w-md mx-auto px-6 py-20 text-center fade-in">
      <div className="card">
        <CheckCircle2 className="w-14 h-14 text-green-500 mx-auto mb-4" />
        <h1 className="text-xl font-semibold text-gray-900 mb-6">Registration Successful</h1>

        <div className="text-left space-y-3 mb-6">
          <Row label="Visitor Name" value={name} />
          <Row label="Visitor ID" value={visitor_id} />
          <Row label="Date & Time" value={new Date(registration_datetime).toLocaleString()} />
        </div>

        <div className="flex items-center justify-center gap-2 text-sm text-blue-600 bg-blue-50 rounded-xl py-2.5 mb-6">
          <Mail className="w-4 h-4" /> Confirmation Email Sent
        </div>

        <Link to="/" className="btn-primary w-full inline-block text-center">
          Go Home
        </Link>
      </div>
    </div>
  );
}

function Row({ label, value }) {
  return (
    <div className="flex justify-between text-sm border-b border-gray-100 pb-2">
      <span className="text-gray-500">{label}</span>
      <span className="font-medium text-gray-900">{value}</span>
    </div>
  );
}
