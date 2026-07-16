import { useRef, useState, useEffect, useCallback } from "react";
import { Camera, RefreshCw } from "lucide-react";

/**
 * Reusable webcam capture widget.
 * Props:
 *   onCapture(blob) - called with the captured JPEG Blob
 */
export default function CameraCapture({ onCapture }) {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);

  const [cameraOn, setCameraOn] = useState(false);
  const [capturedImage, setCapturedImage] = useState(null);
  const [error, setError] = useState("");

  const openCamera = useCallback(async () => {
    setError("");
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true });
      streamRef.current = stream;
      if (videoRef.current) {
        videoRef.current.srcObject = stream;
      }
      setCameraOn(true);
      setCapturedImage(null);
    } catch (err) {
      setError("Could not access camera. Please allow camera permission.");
    }
  }, []);

  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }
    setCameraOn(false);
  }, []);

  useEffect(() => {
    return () => stopCamera();
  }, [stopCamera]);

  const captureFace = () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;
    if (!video || !canvas) return;

    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;
    const ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

    canvas.toBlob(
      (blob) => {
        setCapturedImage(URL.createObjectURL(blob));
        onCapture(blob);
        stopCamera();
      },
      "image/jpeg",
      0.9
    );
  };

  const retake = () => {
    setCapturedImage(null);
    onCapture(null);
    openCamera();
  };

  return (
    <div className="flex flex-col items-center gap-4">
      <div className="w-full max-w-sm aspect-video bg-gray-100 rounded-xl overflow-hidden flex items-center justify-center border border-gray-200">
        {capturedImage ? (
          <img src={capturedImage} alt="Captured face" className="w-full h-full object-cover" />
        ) : (
          <video
            ref={videoRef}
            autoPlay
            playsInline
            muted
            className={`w-full h-full object-cover ${cameraOn ? "block" : "hidden"}`}
          />
        )}
        {!cameraOn && !capturedImage && (
          <p className="text-gray-400 text-sm">Camera preview will appear here</p>
        )}
      </div>

      <canvas ref={canvasRef} className="hidden" />

      {error && <p className="text-red-500 text-sm">{error}</p>}

      <div className="flex gap-3">
        {!cameraOn && !capturedImage && (
          <button type="button" onClick={openCamera} className="btn-primary flex items-center gap-2">
            <Camera className="w-4 h-4" /> Open Camera
          </button>
        )}
        {cameraOn && !capturedImage && (
          <button type="button" onClick={captureFace} className="btn-primary flex items-center gap-2">
            <Camera className="w-4 h-4" /> Capture Face
          </button>
        )}
        {capturedImage && (
          <button type="button" onClick={retake} className="btn-secondary flex items-center gap-2">
            <RefreshCw className="w-4 h-4" /> Retake
          </button>
        )}
      </div>
    </div>
  );
}
