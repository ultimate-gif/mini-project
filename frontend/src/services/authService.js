import api from './api';
import { AUTH_TOKEN_KEY } from '../config';

// Login user and store the auth token
export const login = async (email, password) => {
  try {
    const response = await api.post('/auth/login/', { email, password });
    const { token, user } = response.data;
    
    // Store the token in localStorage
    localStorage.setItem(AUTH_TOKEN_KEY, token);
    
    return { user };
  } catch (error) {
    console.error('Login error:', error);
    throw error;
  }
};

// Logout user by removing the auth token
export const logout = () => {
  localStorage.removeItem(AUTH_TOKEN_KEY);
  // Redirect to login page
  window.location.href = '/login';
};

// Get the current authenticated user
export const getCurrentUser = async () => {
  try {
    const response = await api.get('/auth/user/');
    return response.data;
  } catch (error) {
    console.error('Error fetching current user:', error);
    return null;
  }
};

// Check if user is authenticated
export const isAuthenticated = () => {
  return !!localStorage.getItem(AUTH_TOKEN_KEY);
};

// Get auth token
export const getAuthToken = () => {
  return localStorage.getItem(AUTH_TOKEN_KEY);
};
