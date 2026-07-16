"""Firebase initialization for Firestore-backed visitor storage."""
import logging
import os
import uuid as _uuid
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

logger = logging.getLogger("smart_visitor.firebase")

try:
    import firebase_admin
    from firebase_admin import credentials, firestore, storage
except ImportError:  # pragma: no cover - optional dependency
    firebase_admin = None
    credentials = None
    firestore = None
    storage = None


class MemoryDocument:
    def __init__(self, state, doc_id):
        self._state = state
        self.doc_id = doc_id
        self.reference = self
        self._data = dict(state.get(doc_id, {}))

    @property
    def exists(self):
        return self.doc_id in self._state

    def to_dict(self):
        return dict(self._data)

    def set(self, data):
        self._state[self.doc_id] = dict(data)
        self._data = dict(self._state[self.doc_id])

    def update(self, data):
        self._state[self.doc_id] = {**self._data, **data}
        self._data = dict(self._state[self.doc_id])

    def delete(self):
        self._state.pop(self.doc_id, None)


class MemoryCollection:
    def __init__(self, state):
        self._state = state
        self._filters = []
        self._limit = None

    def where(self, field, op, value):
        self._filters.append((field, op, value))
        return self

    def limit(self, limit):
        self._limit = limit
        return self

    def document(self, doc_id):
        return MemoryDocument(self._state, doc_id)

    def stream(self):
        docs = self._get_matches()
        return [MemoryDocument(self._state, doc_id) for doc_id in docs]

    def get(self):
        docs = self._get_matches()
        if self._limit is not None:
            docs = docs[: self._limit]
        return [MemoryDocument(self._state, doc_id) for doc_id in docs]

    def _get_matches(self):
        matches = []
        for doc_id, data in self._state.items():
            if all(self._matches(data, field, op, value) for field, op, value in self._filters):
                matches.append(doc_id)
        return matches

    def _matches(self, data, field, op, value):
        current_value = data.get(field)
        if op == "==":
            return current_value == value
        if op == "!=":
            return current_value != value
        return False


class MemoryDB:
    def __init__(self):
        self._collections = {}

    def collection(self, name):
        if name not in self._collections:
            self._collections[name] = {}
        return MemoryCollection(self._collections[name])


CRED_PATH = os.getenv("FIREBASE_CREDENTIALS_PATH", "firebase-credentials.json")
if not os.path.isabs(CRED_PATH):
    CRED_PATH = str(BASE_DIR / CRED_PATH)


def initialize_firebase():
    """Initialize Firebase Admin once and fall back to an in-memory store if credentials cannot be used."""
    if firebase_admin is None or credentials is None or firestore is None:
        return None

    try:
        if not firebase_admin._apps:
            cred = credentials.Certificate(CRED_PATH)
            firebase_admin.initialize_app(cred, {
                "storageBucket": os.getenv("FIREBASE_STORAGE_BUCKET", "")
            })
        return firestore.client()
    except Exception as exc:  # pragma: no cover - environment specific
        logger.warning("Firebase initialization failed: %s", exc)
        return None


def get_storage_bucket():
    """
    Get Firebase Storage bucket reference.

    IMPORTANT: Call storage.bucket() with NO arguments so that the SDK uses
    the storageBucket value that was already registered via initialize_firebase().
    Passing the bucket name again as a string triggers a raw GCS lookup which
    fails for new Firebase Storage buckets (*.firebasestorage.app domains).
    """
    if firebase_admin is None or storage is None:
        logger.warning("firebase_admin or storage module not available")
        return None

    if not firebase_admin._apps:
        logger.warning("Firebase app not initialized")
        return None

    bucket_name = os.getenv("FIREBASE_STORAGE_BUCKET", "").strip()
    if not bucket_name:
        logger.warning("FIREBASE_STORAGE_BUCKET not set in server/.env")
        return None

    try:
        # No argument → uses the storageBucket from initialize_firebase() options.
        # This is the correct way; passing bucket_name again would bypass the
        # SDK's own resolution and hit the raw GCS API with the wrong host.
        bucket = storage.bucket()
        logger.info("Firebase Storage bucket resolved: %s", bucket.name)
        return bucket
    except Exception as exc:
        logger.warning("Firebase Storage bucket not accessible: %s", exc)
        return None


def _save_image_locally(visitor_id: str, image_bytes: bytes, content_type: str) -> str:
    """
    Save visitor image to the local uploads/ directory and return a relative URL.
    Used as a fallback when Firebase Storage is not available.
    """
    extension = "jpg"
    if "png" in content_type:
        extension = "png"
    elif "gif" in content_type:
        extension = "gif"
    elif "webp" in content_type:
        extension = "webp"

    uploads_dir = BASE_DIR / "uploads"
    uploads_dir.mkdir(exist_ok=True)

    filename = f"{visitor_id}.{extension}"
    file_path = uploads_dir / filename
    file_path.write_bytes(image_bytes)

    local_url = f"http://localhost:8000/uploads/{filename}"
    logger.info("[Local Fallback] Image saved locally: %s → %s", file_path, local_url)
    return local_url


async def upload_image_to_storage(visitor_id: str, image_bytes: bytes, content_type: str) -> str:
    """
    Upload visitor face image to Firebase Storage and return a download URL.

    URL strategy (tried in order):
      1. Firebase token-based URL  – works with any Storage security rules,
         survives page refresh, no ACL change required.
      2. make_public() + public_url – works when Storage rules allow public read.
      3. Signed URL (v4, 10-year)   – works when service account has the
         iam.serviceAccounts.signBlob permission.
      4. Local file fallback        – saves to uploads/ dir when Firebase Storage
         is unavailable (e.g. bucket not yet created in Firebase Console).
    """
    bucket = get_storage_bucket()
    if bucket is None:
        logger.warning(
            "Firebase Storage bucket not available. Falling back to local file storage."
        )
        return _save_image_locally(visitor_id, image_bytes, content_type)

    # Determine file extension from content-type
    extension = "jpg"
    if "png" in content_type:
        extension = "png"
    elif "gif" in content_type:
        extension = "gif"
    elif "webp" in content_type:
        extension = "webp"

    blob_path = f"visitor_faces/{visitor_id}.{extension}"
    blob = bucket.blob(blob_path)

    try:
        logger.info("Uploading visitor image → Firebase Storage: %s", blob_path)
        blob.upload_from_string(image_bytes, content_type=content_type)
        # Reload blob metadata so download_token is available
        blob.reload()
        logger.info("Upload complete: %s", blob_path)
    except Exception as upload_exc:
        logger.warning(
            "Firebase Storage upload failed (%s). Falling back to local file storage.", upload_exc
        )
        return _save_image_locally(visitor_id, image_bytes, content_type)

    # ── Strategy 1: Firebase token-based download URL ────────────────────────
    # After upload, Firebase automatically creates a download token stored in
    # blob metadata under the key "firebaseStorageDownloadTokens". We build the
    # standard Firebase download URL from it. This URL works regardless of
    # Storage security rules and is permanent (until the token is revoked).
    try:
        token = (blob.metadata or {}).get("firebaseStorageDownloadTokens", "")
        if token:
            bucket_name = bucket.name
            encoded_path = blob_path.replace("/", "%2F")
            download_url = (
                f"https://firebasestorage.googleapis.com/v0/b/{bucket_name}"
                f"/o/{encoded_path}?alt=media&token={token}"
            )
            logger.info("[Strategy 1] Firebase token URL: %s", download_url)
            return download_url
        else:
            logger.warning(
                "[Strategy 1] No firebaseStorageDownloadTokens in blob metadata; "
                "trying next strategy."
            )
    except Exception as token_exc:
        logger.warning("[Strategy 1] Token URL failed: %s", token_exc)

    # ── Strategy 2: make_public() ────────────────────────────────────────────
    # Works when Firebase Storage rules allow public reads or allUsers has
    # storage.objectViewer on the bucket.
    try:
        blob.make_public()
        download_url = blob.public_url
        logger.info("[Strategy 2] Public URL: %s", download_url)
        return download_url
    except Exception as public_exc:
        logger.warning("[Strategy 2] make_public failed: %s", public_exc)

    # ── Strategy 3: Signed URL (v4, 10-year) ────────────────────────────────
    # Requires the service account to have the
    # roles/iam.serviceAccounts.signBlob permission.
    try:
        import datetime
        expiry = datetime.timedelta(days=3650)  # ~10 years
        download_url = blob.generate_signed_url(
            expiration=expiry,
            method="GET",
            version="v4",
        )
        logger.info("[Strategy 3] Signed URL generated for: %s", blob_path)
        return download_url
    except Exception as sign_exc:
        logger.warning("[Strategy 3] Signed URL failed for %s: %s", blob_path, sign_exc)

    # ── Strategy 4: Local file fallback ─────────────────────────────────────
    logger.warning("All Firebase URL strategies failed. Falling back to local file storage.")
    return _save_image_locally(visitor_id, image_bytes, content_type)


firebase_db = initialize_firebase()
db = firebase_db if firebase_db is not None else MemoryDB()

VISITORS_COLLECTION = "visitors"
VISIT_LOGS_COLLECTION = "visit_logs"
