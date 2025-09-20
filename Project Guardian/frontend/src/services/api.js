import axios from 'axios';

// Base API configuration
const BASE_URL = 'http://localhost:5000/api'; // Change this to your backend URL

export const api = axios.create({
  baseURL: BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor
api.interceptors.request.use(
  config => {
    // Add auth token if available
    const token = config.headers.Authorization?.replace('Bearer ', '');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  error => {
    return Promise.reject(error);
  },
);

// Response interceptor
api.interceptors.response.use(
  response => {
    return response;
  },
  error => {
    // Handle common errors
    if (error.response?.status === 401) {
      // Unauthorized - token might be expired
      // You might want to trigger logout here
      console.log('Unauthorized access - token may be expired');
    }
    return Promise.reject(error);
  },
);

// API endpoints
export const authAPI = {
  login: (email, password) => api.post('/auth/login', {email, password}),
  register: userData => api.post('/auth/register', userData),
  getProfile: () => api.get('/auth/profile'),
  updateProfile: profileData => api.put('/auth/profile', profileData),
};

export const guardianAPI = {
  getChildren: () => api.get('/guardian/children'),
  addChild: childData => api.post('/guardian/children', childData),
  getChild: childId => api.get(`/guardian/children/${childId}`),
  updateChild: (childId, childData) =>
    api.put(`/guardian/children/${childId}`, childData),
  deleteChild: childId => api.delete(`/guardian/children/${childId}`),
  getDashboard: () => api.get('/guardian/dashboard'),
};

export const monitoringAPI = {
  analyzeContent: data => api.post('/monitoring/analyze', data),
  getActivityLogs: (childId, params) =>
    api.get(`/monitoring/activity/${childId}`, {params}),
  getRiskTrends: (childId, params) =>
    api.get(`/monitoring/risk-trends/${childId}`, {params}),
};

export const alertsAPI = {
  getAlerts: params => api.get('/alerts/', {params}),
  getAlert: alertId => api.get(`/alerts/${alertId}`),
  markAlertRead: alertId => api.put(`/alerts/${alertId}/read`),
  markAllAlertsRead: () => api.put('/alerts/mark-all-read'),
  getAlertStats: () => api.get('/alerts/stats'),
  getEducationalResources: () => api.get('/alerts/educational-resources'),
};

export default api;
