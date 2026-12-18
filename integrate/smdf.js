// Place this file inside: project(NEXORA)/Integrate/api.js
// This handles all communication between NEXORA_frontend and NEXORA_backend.

const API_BASE = "http://127.0.0.1:8000"; // Update port if your backend runs elsewhere

/**
 * Send a request to the backend and return the JSON response.
 * @param {string} path - Endpoint path, e.g. "/api/action"
 * @param {object} options - Fetch options (method, body, headers, etc.)
 */
export async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {}),
    },
    ...options,
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(data.detail || data.error || `Request failed (${response.status})`);
  }

  return data;
}

/**
 * Convenience helper for GET requests
 */
export function get(path) {
  return apiRequest(path, { method: "GET" });
}

/**
 * Convenience helper for POST requests
 */
export function post(path, body) {
  return apiRequest(path, {
    method: "POST",
    body: JSON.stringify(body),
  });
}
