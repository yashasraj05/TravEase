// Basic configuration (editable)
const API_CONFIG = {
  baseURL: 'https://8080-kode-ws-7948d1d65.hebbale.academy', // Configure the relevant backend url
  headers: {
  "Content-Type": "application/json",
  },
};
  
  // Utility function to build the full URL
  const buildURL = (endpoint) => {
    // ensure endpoint starts with /
    const path = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
    return `${API_CONFIG.baseURL}${path}`;
  };
  
  // Utility function to handle API responses (safe for empty bodies)
  const handleResponse = async (response) => {
    if (!response.ok) {
      // try to parse error body, otherwise include status
      let errorBody = {};
      try {
        errorBody = await response.json();
      } catch (e) {
        // ignore parse error
      }
      const message =
        errorBody && errorBody.message
          ? errorBody.message
          : `HTTP error! status: ${response.status}`;
      const err = new Error(message);
      err.status = response.status;
      err.body = errorBody;
      throw err;
    }
  
    // If no content (204), return null
    if (response.status === 204) return null;
  
    // Try parsing JSON, but tolerate non-JSON
    try {
      return await response.json();
    } catch (e) {
      return null;
    }
  };
  
  // Export buildURL and API_CONFIG so other modules can use them
  export { buildURL, API_CONFIG };
  
  // API Service with HTTP methods
  class ApiService {
    // GET request with optional query params
    static async get(endpoint, params = {}) {
      try {
        const queryString = new URLSearchParams(params).toString();
        const url = `${buildURL(endpoint)}${queryString ? `?${queryString}` : ""}`;
  
        const response = await fetch(url, {
          method: "GET",
          headers: API_CONFIG.headers,
        });
  
        return await handleResponse(response);
      } catch (error) {
        console.error("GET Request Error:", error);
        throw error;
      }
    }
  
    // POST request
    static async post(endpoint, data = {}) {
      try {
        const response = await fetch(buildURL(endpoint), {
          method: "POST",
          headers: API_CONFIG.headers,
          body: JSON.stringify(data),
        });
  
        return await handleResponse(response);
      } catch (error) {
        console.error("POST Request Error:", error);
        throw error;
      }
    }
  
    // PUT request
    static async put(endpoint, data = {}) {
      try {
        const response = await fetch(buildURL(endpoint), {
          method: "PUT",
          headers: API_CONFIG.headers,
          body: JSON.stringify(data),
        });
  
        return await handleResponse(response);
      } catch (error) {
        console.error("PUT Request Error:", error);
        throw error;
      }
    }
  
    // PATCH request
    static async patch(endpoint, data = {}) {
      try {
        const response = await fetch(buildURL(endpoint), {
          method: "PATCH",
          headers: API_CONFIG.headers,
          body: JSON.stringify(data),
        });
  
        return await handleResponse(response);
      } catch (error) {
        console.error("PATCH Request Error:", error);
        throw error;
      }
    }
  
    // DELETE request
    static async delete(endpoint) {
      try {
        const response = await fetch(buildURL(endpoint), {
          method: "DELETE",
          headers: API_CONFIG.headers,
        });
  
        return await handleResponse(response);
      } catch (error) {
        console.error("DELETE Request Error:", error);
        throw error;
      }
    }
  
    // Method to update/add headers (e.g., auth token)
    static setHeader(key, value) {
      API_CONFIG.headers = {
        ...API_CONFIG.headers,
        [key]: value,
      };
    }
  
    // POST with streaming response handler (SSE-like or newline-delimited JSON)
    // onChunk is an async function called with parsed JSON for each chunk
    static async postWithStream(endpoint, data = {}, onChunk = null, options = {}) {
      try {
        const streamHeaders = {
          ...API_CONFIG.headers,
          Accept: "text/event-stream, application/json",
          ...options.headers,
        };
  
        const response = await fetch(buildURL(endpoint), {
          method: "POST",
          headers: streamHeaders,
          body: JSON.stringify(data),
        });
  
        if (!response.ok) {
          const errBody = await response.text().catch(() => null);
          throw new Error(`HTTP error! status: ${response.status} body: ${errBody}`);
        }
  
        if (!response.body) {
          throw new Error("ReadableStream not supported in this browser.");
        }
  
        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = "";
  
        while (true) {
          const { done, value } = await reader.read();
          if (done) {
            // process any remaining buffer
            if (buffer.trim() && onChunk) {
              try {
                const parsed = tryParseChunk(buffer);
                if (parsed !== null) await onChunk(parsed);
              } catch (e) {
                console.warn("Error parsing final chunk:", e);
              }
            }
            break;
          }
  
          buffer += decoder.decode(value, { stream: true });
  
          // Process lines (handle SSE 'data: ' and newline-delimited JSON)
          let newlineIndex;
          while ((newlineIndex = buffer.indexOf("\n")) !== -1) {
            const line = buffer.slice(0, newlineIndex).trim();
            buffer = buffer.slice(newlineIndex + 1);
  
            if (!line) continue;
  
            // typical SSE lines may start with "data: "
            const processed = line.startsWith("data:")
              ? line.replace(/^data:\s*/, "")
              : line;
  
            if (!processed) continue;
  
            if (onChunk) {
              try {
                const parsed = tryParseChunk(processed);
                if (parsed !== null) await onChunk(parsed);
              } catch (e) {
                console.warn("Error parsing chunk:", e);
              }
            }
          }
        }
  
        return { success: true };
      } catch (error) {
        console.error("Streaming POST Request Error:", error);
        throw error;
      }
    }
  }
  
  // Helper: try to parse JSON and return null if fails
function tryParseChunk(str) {
try {
    return JSON.parse(str);
} catch (e) {
    // if it's not JSON, return the raw string
    return str;
}
}
  
  export default ApiService;
  