import { Link } from "react-router-dom";
import {
  ScanFace,
  UserPlus,
  Clock,
  Mail,
  LayoutDashboard,
  ShieldCheck,
  Camera,
  Database,
} from "lucide-react";

const features = [
  { icon: UserPlus, title: "Online Registration", desc: "Visitors register digitally in minutes, no paper registers needed." },
  { icon: ScanFace, title: "Face Recognition", desc: "AI verifies visitor identity using their captured face at entry and exit." },
  { icon: Clock, title: "Entry & Exit Logs", desc: "Every visit is timestamped automatically and stored securely." },
  { icon: Mail, title: "Email Confirmations", desc: "Automatic emails for registration, entry, and exit events." },
  { icon: LayoutDashboard, title: "Admin Dashboard", desc: "Monitor visitors, search records, and manage data in real time." },
  { icon: ShieldCheck, title: "Secure & Private", desc: "Data protected with Firebase security rules and SSL/TLS." },
];

const steps = [
  { step: "1", title: "Register", desc: "Visitor fills a short form and captures a face photo." },
  { step: "2", title: "Verify", desc: "AI generates a face encoding and stores it securely." },
  { step: "3", title: "Entry", desc: "Camera recognizes the visitor's face and logs entry time." },
  { step: "4", title: "Exit", desc: "Camera recognizes the visitor again and logs exit time." },
];

const techStack = [
  "React.js", "Tailwind CSS", "FastAPI", "OpenCV",
  "face_recognition", "Firebase Firestore", "Firebase Auth", "Firebase Storage",
];

export default function HomePage() {
  return (
    <div>
      {/* Hero */}
      <section className="max-w-6xl mx-auto px-6 py-20 text-center fade-in">
        <div className="inline-flex items-center gap-2 bg-blue-50 text-blue-700 px-4 py-1.5 rounded-full text-sm font-medium mb-6">
          <Camera className="w-4 h-4" /> AI-Powered Visitor Management
        </div>
        <h1 className="text-4xl md:text-5xl font-bold text-gray-900 mb-4">
          AI-Based Smart Visitor Management System
        </h1>
        <p className="text-gray-500 max-w-2xl mx-auto mb-8">
          Replace manual visitor registers with a secure, face-recognition powered
          digital platform for registration, entry, and exit tracking.
        </p>
        <div className="flex items-center justify-center gap-4">
          <Link to="/register" className="btn-primary">Register Visitor</Link>
          <Link to="/admin/login" className="btn-secondary">Admin Login</Link>
        </div>
      </section>

      {/* About */}
      <section className="max-w-6xl mx-auto px-6 py-12">
        <div className="card fade-in">
          <h2 className="text-2xl font-semibold mb-3 text-gray-900">About the Project</h2>
          <p className="text-gray-500 leading-relaxed">
            This system digitizes the visitor management process for offices, colleges,
            and institutions. Visitors register online and capture a face photo. The
            system uses AI-based face recognition to verify identity during entry and
            exit, automatically records timestamps, and keeps admins informed through
            a simple dashboard.
          </p>
        </div>
      </section>

      {/* Features */}
      <section className="max-w-6xl mx-auto px-6 py-12">
        <h2 className="text-2xl font-semibold text-center mb-10 text-gray-900">Features</h2>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {features.map(({ icon: Icon, title, desc }) => (
            <div key={title} className="card hover:shadow-lg transition-shadow duration-200">
              <div className="w-11 h-11 rounded-xl bg-blue-50 flex items-center justify-center mb-4">
                <Icon className="w-5 h-5 text-blue-600" />
              </div>
              <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
              <p className="text-sm text-gray-500">{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* How it works */}
      <section className="bg-white border-y border-gray-100 py-14">
        <div className="max-w-6xl mx-auto px-6">
          <h2 className="text-2xl font-semibold text-center mb-10 text-gray-900">How It Works</h2>
          <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-6">
            {steps.map(({ step, title, desc }) => (
              <div key={step} className="text-center">
                <div className="w-10 h-10 mx-auto rounded-full bg-blue-600 text-white flex items-center justify-center font-semibold mb-3">
                  {step}
                </div>
                <h3 className="font-semibold text-gray-900 mb-1">{title}</h3>
                <p className="text-sm text-gray-500">{desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Tech stack */}
      <section className="max-w-6xl mx-auto px-6 py-14">
        <h2 className="text-2xl font-semibold text-center mb-8 text-gray-900 flex items-center justify-center gap-2">
          <Database className="w-5 h-5 text-blue-600" /> Technology Stack
        </h2>
        <div className="flex flex-wrap justify-center gap-3">
          {techStack.map((t) => (
            <span key={t} className="bg-gray-100 text-gray-700 text-sm px-4 py-2 rounded-full">
              {t}
            </span>
          ))}
        </div>
      </section>
    </div>
  );
}
