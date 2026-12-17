import axios from 'axios';

const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
console.log('[API] Using API_URL:', API_URL);

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false, // Don't send cookies, we use JWT in headers
  timeout: 30000, // 30 second timeout
});

// Add a request interceptor to include the JWT token
api.interceptors.request.use(
  (config) => {
    console.log('[API] Request:', config.method.toUpperCase(), config.url);
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    console.error('[API] Request error:', error);
    return Promise.reject(error);
  }
);

// Add a response interceptor to handle token refresh
api.interceptors.response.use(
  (response) => {
    console.log('[API] Response:', response.status, response.config.url);
    return response;
  },
  async (error) => {
    console.error('[API] Response error:', error.message, error.config?.url);
    const originalRequest = error.config;

    // If error is 401 and we haven't retried yet
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const refreshToken = localStorage.getItem('refreshToken');
        if (refreshToken) {
          const response = await axios.post(`${API_URL}/api/auth/refresh/`, {
            refresh: refreshToken,
          });

          const { access } = response.data;
          localStorage.setItem('accessToken', access);

          // Retry the original request with new token
          originalRequest.headers.Authorization = `Bearer ${access}`;
          return api(originalRequest);
        }
      } catch (refreshError) {
        // If refresh fails, clear tokens and redirect to login
        localStorage.removeItem('accessToken');
        localStorage.removeItem('refreshToken');
        localStorage.removeItem('user');
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export const authAPI = {
  login: (username, password) =>
    api.post('/api/auth/login/', { username, password }),
  
  logout: (refreshToken) =>
    api.post('/api/auth/logout/', { refresh: refreshToken }),
  
  verifyToken: () =>
    api.get('/api/auth/verify/'),
  
  getUserProfile: () =>
    api.get('/api/auth/profile/'),
};

export const deviceAPI = {
  // List all devices (optional query: ?active=true/false)
  getDevices: (params = {}) =>
    api.get('/api/devices/', { params }),
  
  // Get a single device by ID
  getDevice: (id) =>
    api.get(`/api/devices/${id}/`),
  
  // Create a new device
  createDevice: (deviceData) =>
    api.post('/api/devices/', deviceData),
  
  // Update a device (full update)
  updateDevice: (id, deviceData) =>
    api.put(`/api/devices/${id}/`, deviceData),
  
  // Partial update a device
  patchDevice: (id, deviceData) =>
    api.patch(`/api/devices/${id}/`, deviceData),
  
  // Delete a device
  deleteDevice: (id) =>
    api.delete(`/api/devices/${id}/`),
  
  // Send Wake-on-LAN packet
  wakeDevice: (id) =>
    api.post(`/api/devices/${id}/wake/`),

  // Check whether a device is reachable right now
  getDeviceStatus: (id) =>
    api.get(`/api/devices/${id}/status/`),

  // Check all devices at once (optional query: ?active=true/false)
  getAllDeviceStatuses: (params = {}) =>
    api.get('/api/devices/status/', { params }),
};

export default api;
