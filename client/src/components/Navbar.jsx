import { Link } from "react-router-dom";
import { ShieldCheck } from "lucide-react";

export default function Navbar() {
  return (
    <nav className="bg-white border-b border-gray-100 shadow-sm sticky top-0 z-50">
      <div className="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2 font-semibold text-lg text-blue-700">
          <ShieldCheck className="w-6 h-6" />
          Smart Visitor System
        </Link>
        <div className="flex items-center gap-3">
          <Link to="/register" className="btn-secondary text-sm">
            Register Visitor
          </Link>
          <Link to="/admin/login" className="btn-primary text-sm">
            Admin Login
          </Link>
        </div>
      </div>
    </nav>
  );
}
