import axios from 'axios';
import toast from 'react-hot-toast';

const API_BASE_URL = 'http://localhost:5000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  withCredentials: true,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    const message = error.response?.data?.error || 'Something went wrong';
    toast.error(message);
    return Promise.reject(error);
  }
);

export const submitComplaint = async (formData) => {
  try {
    const response = await api.post('/complaint/submit', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const trackComplaint = async (trackingId) => {
  try {
    const response = await api.get(`/complaint/track/${trackingId}`);
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const adminLogin = async (credentials) => {
  try {
    const response = await api.post('/admin/login', credentials);
    if (response.data.success) {
      localStorage.setItem('admin', JSON.stringify(response.data.admin));
    }
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const adminLogout = async () => {
  try {
    const response = await api.post('/admin/logout');
    localStorage.removeItem('admin');
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const getDashboardStats = async () => {
  try {
    const response = await api.get('/admin/dashboard/stats');
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const getAllComplaints = async (page = 1, filters = {}) => {
  try {
    const params = new URLSearchParams({ page, ...filters });
    const response = await api.get(`/admin/complaints?${params}`);
    return response.data;
  } catch (error) {
    throw error;
  }
};

export const updateComplaint = async (trackingId, data) => {
  try {
    const response = await api.put(`/admin/complaint/${trackingId}/update`, data);
    return response.data;
  } catch (error) {
    throw error;
  }
};

export default api;