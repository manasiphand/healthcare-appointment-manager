import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add token to requests if available
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Handle 401 errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

// Auth APIs
export const authAPI = {
  register: (data) => api.post('/api/v1/auth/register', data),
  login: (data) => api.post('/api/v1/auth/login-json', data),
};

// Doctor APIs
export const doctorAPI = {
  search: (specialization = '') =>
    api.get(`/api/v1/doctors/search?specialization=${specialization}`),
  getById: (id) => api.get(`/api/v1/doctors/${id}`),
  create: (data) => api.post('/api/v1/doctors/', data),
  update: (id, data) => api.put(`/api/v1/doctors/${id}`, data),
  addLeave: (doctorId, data) => api.post(`/api/v1/doctors/${doctorId}/leaves`, data),
  getLeaves: (doctorId) => api.get(`/api/v1/doctors/${doctorId}/leaves`),
};

// Appointment APIs
export const appointmentAPI = {
  create: (data) => api.post('/api/v1/appointments/', data),
  getMyAppointments: () => api.get('/api/v1/appointments/my-appointments'),
  getById: (id) => api.get(`/api/v1/appointments/${id}`),
  addPostVisitNotes: (id, data) =>
    api.post(`/api/v1/appointments/${id}/post-visit-notes`, data),
  cancel: (id) => api.put(`/api/v1/appointments/${id}/cancel`),
  getAvailableSlots: (doctorId, date) =>
    api.get(`/api/v1/appointments/doctors/${doctorId}/available-slots?date=${date}`),
};

export default api;
