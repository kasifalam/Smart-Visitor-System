import axios from "axios";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

/**
 * Real-time polling service for visitor data and logs.
 * Since we're using demo mode, this implements polling instead of WebSocket.
 * For production with Firebase, use actual Firestore listeners.
 */

class RealtimeService {
  constructor() {
    this.visitorsSubscribers = new Set();
    this.logsSubscribers = new Set();
    this.pollInterval = 2000; // Poll every 2 seconds for real-time feel
    this.visitorsTimer = null;
    this.logsTimer = null;
  }

  /**
   * Subscribe to visitor updates
   * @param {Function} callback - Called with updated visitors array
   * @returns {Function} Unsubscribe function
   */
  subscribeToVisitors(callback) {
    this.visitorsSubscribers.add(callback);

    // Start polling if not already running
    if (this.visitorsTimer === null) {
      this.pollVisitors();
    }

    // Return unsubscribe function
    return () => {
      this.visitorsSubscribers.delete(callback);
      if (this.visitorsSubscribers.size === 0) {
        clearInterval(this.visitorsTimer);
        this.visitorsTimer = null;
      }
    };
  }

  /**
   * Subscribe to visit logs updates
   * @param {Function} callback - Called with updated logs array
   * @returns {Function} Unsubscribe function
   */
  subscribeToLogs(callback) {
    this.logsSubscribers.add(callback);

    // Start polling if not already running
    if (this.logsTimer === null) {
      this.pollLogs();
    }

    // Return unsubscribe function
    return () => {
      this.logsSubscribers.delete(callback);
      if (this.logsSubscribers.size === 0) {
        clearInterval(this.logsTimer);
        this.logsTimer = null;
      }
    };
  }

  /**
   * Poll for visitor updates
   */
  async pollVisitors() {
    const fetchVisitors = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/visitors`);
        this.visitorsSubscribers.forEach((callback) => {
          callback(response.data);
        });
      } catch (error) {
        console.error("Error polling visitors:", error);
      }
    };

    // Fetch immediately
    await fetchVisitors();

    // Then poll at intervals
    this.visitorsTimer = setInterval(fetchVisitors, this.pollInterval);
  }

  /**
   * Poll for visit logs updates
   */
  async pollLogs() {
    const fetchLogs = async () => {
      try {
        const response = await axios.get(`${API_BASE_URL}/visitlogs`);
        this.logsSubscribers.forEach((callback) => {
          callback(response.data);
        });
      } catch (error) {
        console.error("Error polling logs:", error);
      }
    };

    // Fetch immediately
    await fetchLogs();

    // Then poll at intervals
    this.logsTimer = setInterval(fetchLogs, this.pollInterval);
  }

  /**
   * Stop all polling
   */
  stopAll() {
    if (this.visitorsTimer) {
      clearInterval(this.visitorsTimer);
      this.visitorsTimer = null;
    }
    if (this.logsTimer) {
      clearInterval(this.logsTimer);
      this.logsTimer = null;
    }
    this.visitorsSubscribers.clear();
    this.logsSubscribers.clear();
  }
}

export default new RealtimeService();
