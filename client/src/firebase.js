// Firebase client config - used only for Admin Authentication (email/password).
// When no Firebase values are present, the app falls back to a local mock auth flow
// so the dashboard can still be tested end to end.
import { initializeApp, getApps } from "firebase/app";
import {
  getAuth as getFirebaseAuth,
  signInWithEmailAndPassword as firebaseSignIn,
  onAuthStateChanged as firebaseOnAuthStateChanged,
  signOut as firebaseSignOut,
} from "firebase/auth";

const firebaseConfig = {
  apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
  authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
  projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID,
  storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET,
  messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID,
  appId: import.meta.env.VITE_FIREBASE_APP_ID,
};

// Check if we should use demo mode or Firebase
const demoMode = import.meta.env.VITE_DEMO_MODE === "true";
const hasFirebaseConfig = !demoMode && Object.values(firebaseConfig).every(Boolean);

let app = null;
let auth = null;

if (hasFirebaseConfig) {
  app = getApps().length ? getApps()[0] : initializeApp(firebaseConfig);
  auth = getFirebaseAuth(app);
} else {
  const listeners = new Set();
  const mockAuth = {
    currentUser: null,
    onAuthStateChanged(callback) {
      listeners.add(callback);
      callback(this.currentUser);
      return () => listeners.delete(callback);
    },
    _setUser(user) {
      this.currentUser = user;
      listeners.forEach((listener) => listener(user));
    },
  };
  auth = mockAuth;
}

export const signInWithEmailAndPassword = async (email, password) => {
  if (!hasFirebaseConfig) {
    // Demo mode - use mock authentication
    const trimmedEmail = email.trim().toLowerCase();
    const trimmedPassword = password.trim();
    
    if (trimmedEmail === "admin@test.com" && trimmedPassword === "admin123") {
      const user = { uid: "demo-admin", email: trimmedEmail };
      auth._setUser(user);
      return { user };
    }
    throw new Error("Invalid email or password.");
  }
  return firebaseSignIn(auth, email, password);
};

export const onAuthStateChanged = (authInstance, callback) => {
  if (!hasFirebaseConfig) {
    return authInstance.onAuthStateChanged(callback);
  }
  return firebaseOnAuthStateChanged(authInstance, callback);
};

export const signOut = async () => {
  if (!hasFirebaseConfig) {
    auth._setUser(null);
    return;
  }
  return firebaseSignOut(auth);
};

export { auth };
export default app;
