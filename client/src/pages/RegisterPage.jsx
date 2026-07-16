import { useState } from "react";
import { useNavigate } from "react-router-dom";
import CameraCapture from "../components/CameraCapture";
import { registerVisitor } from "../services/api";

const initialForm = {
  full_name: "",
  email: "",
  phone: "",
  purpose: "",
  person_to_meet: "",
};

export default function RegisterPage() {
  const navigate = useNavigate();
  const [form, setForm] = useState(initialForm);
  const [faceBlob, setFaceBlob] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const validate = () => {
    if (!form.full_name.trim()) return "Full name is required.";
    if (!/^\S+@\S+\.\S+$/.test(form.email)) return "Please enter a valid email address.";
    if (!/^\+?[0-9]{7,15}$/.test(form.phone)) return "Please enter a valid phone number.";
    if (!form.purpose.trim()) return "Purpose of visit is required.";
    if (!form.person_to_meet.trim()) return "Person to meet is required.";
    if (!faceBlob) return "Please capture your face photo.";
    return "";
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");

    const validationError = validate();
    if (validationError) {
      setError(validationError);
      return;
    }

    const formData = new FormData();
    Object.entries(form).forEach(([key, value]) => formData.append(key, value));
    formData.append("face_image", faceBlob, "face.jpg");

    setLoading(true);
    try {
      const res = await registerVisitor(formData);
      navigate("/registration-success", { state: res.data });
    } catch (err) {
      setError(err.response?.data?.detail || "Registration failed. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-2xl mx-auto px-6 py-14 fade-in">
      <h1 className="text-2xl font-semibold text-gray-900 mb-1">Visitor Registration</h1>
      <p className="text-gray-500 mb-8">Please fill in your details and capture your photo.</p>

      <form onSubmit={handleSubmit} className="card space-y-5">
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
          <input
            name="full_name"
            value={form.full_name}
            onChange={handleChange}
            className="input-field"
            placeholder="John Doe"
          />
        </div>

        <div className="grid sm:grid-cols-2 gap-5">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input
              name="email"
              type="email"
              value={form.email}
              onChange={handleChange}
              className="input-field"
              placeholder="john@example.com"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Phone Number</label>
            <input
              name="phone"
              value={form.phone}
              onChange={handleChange}
              className="input-field"
              placeholder="9876543210"
            />
          </div>
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Purpose of Visit</label>
          <input
            name="purpose"
            value={form.purpose}
            onChange={handleChange}
            className="input-field"
            placeholder="Meeting, Interview, Delivery..."
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">Person to Meet</label>
          <input
            name="person_to_meet"
            value={form.person_to_meet}
            onChange={handleChange}
            className="input-field"
            placeholder="Mr. Sharma"
          />
        </div>

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-3">Face Photo</label>
          <CameraCapture onCapture={setFaceBlob} />
        </div>

        {error && (
          <div className="bg-red-50 text-red-600 text-sm px-4 py-3 rounded-xl">{error}</div>
        )}

        <button type="submit" disabled={loading} className="btn-primary w-full">
          {loading ? "Submitting..." : "Submit"}
        </button>
      </form>
    </div>
  );
}
