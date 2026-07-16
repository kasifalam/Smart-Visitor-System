import { useState } from "react";
import CameraCapture from "../components/CameraCapture";
import { recordExit } from "../services/api";
import { LogOut, CheckCircle2 } from "lucide-react";

export default function ExitPage() {
  const [faceBlob, setFaceBlob] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleVerify = async () => {
    if (!faceBlob) {
      setError("Please capture your face first.");
      return;
    }
    setError("");
    setLoading(true);
    const formData = new FormData();
    formData.append("face_image", faceBlob, "face.jpg");
    try {
      const res = await recordExit(formData);
      setResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Face not recognized. Please try again.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="max-w-lg mx-auto px-6 py-16 fade-in">
      <div className="flex items-center gap-2 mb-1">
        <LogOut className="w-6 h-6 text-blue-600" />
        <h1 className="text-2xl font-semibold text-gray-900">Visitor Exit</h1>
      </div>
      <p className="text-gray-500 mb-8">Look at the camera to verify your identity before leaving.</p>

      <div className="card">
        {result ? (
          <div className="text-center">
            <CheckCircle2 className="w-14 h-14 text-green-500 mx-auto mb-4" />
            <h2 className="text-lg font-semibold text-gray-900 mb-2">Thank You, {result.visitor_name}!</h2>
            <p className="text-gray-500 mb-1">Exit Recorded Successfully</p>
            <p className="text-sm text-gray-400">
              Exit Time: {new Date(result.exit_time).toLocaleString()}
            </p>
          </div>
        ) : (
          <>
            <CameraCapture onCapture={setFaceBlob} />
            {error && (
              <div className="bg-red-50 text-red-600 text-sm px-4 py-3 rounded-xl mt-4">{error}</div>
            )}
            <button
              onClick={handleVerify}
              disabled={loading || !faceBlob}
              className="btn-primary w-full mt-5"
            >
              {loading ? "Verifying..." : "Verify & Record Exit"}
            </button>
          </>
        )}
      </div>
    </div>
  );
}
