"""
Lightweight face-recognition helpers for local demo mode.

This project no longer depends on the heavy native face_recognition stack
for local testing. Instead, it creates a compact image fingerprint from the
uploaded bytes so registration and entry/exit can still be exercised end to end.
"""
import hashlib
import os
from io import BytesIO

from PIL import Image
from dotenv import load_dotenv

load_dotenv()

TOLERANCE = float(os.getenv("FACE_MATCH_TOLERANCE", "0.5"))


def _build_image_fingerprint(image_bytes: bytes) -> str:
    """Generate a deterministic fingerprint from the uploaded image bytes."""
    if not image_bytes:
        raise ValueError("Image is empty.")

    try:
        with Image.open(BytesIO(image_bytes)) as img:
            img = img.convert("RGB")
            img = img.resize((16, 16), Image.Resampling.LANCZOS)
            pixels = list(img.getdata())
            payload = repr(pixels).encode("utf-8")
            return hashlib.sha256(payload).hexdigest()
    except Exception:
        return hashlib.sha256(image_bytes).hexdigest()


def generate_face_encoding(image_bytes: bytes):
    """Return a compact fingerprint for the image bytes."""
    try:
        return _build_image_fingerprint(image_bytes)
    except Exception:
        return None


def compare_faces(known_encoding, unknown_encoding):
    """Compare two fingerprint strings and return a match result."""
    if not known_encoding or not unknown_encoding:
        return False, 1.0

    known = str(known_encoding)
    unknown = str(unknown_encoding)
    is_match = known == unknown
    distance = 0.0 if is_match else 1.0
    return bool(is_match), float(distance)


def find_matching_visitor(unknown_encoding: list, visitors: list):
    """Return the best visitor match based on the fingerprint comparison."""
    best_match = None
    best_distance = float("inf")

    for visitor in visitors:
        stored_encoding = visitor.get("face_encoding")
        if not stored_encoding:
            continue
        is_match, distance = compare_faces(stored_encoding, unknown_encoding)
        if is_match and distance < best_distance:
            best_distance = distance
            best_match = visitor

    return best_match
