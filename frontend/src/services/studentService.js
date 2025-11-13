import api from './api';

// Get all students
export const getStudents = async (params = {}) => {
  try {
    const response = await api.get('/students/', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching students:', error);
    throw error;
  }
};

// Get a single student by ID
export const getStudent = async (id) => {
  try {
    const response = await api.get(`/students/${id}/`);
    return response.data;
  } catch (error) {
    console.error(`Error fetching student ${id}:`, error);
    throw error;
  }
};

// Create a new student
export const createStudent = async (studentData) => {
  try {
    const response = await api.post('/students/', studentData);
    return response.data;
  } catch (error) {
    console.error('Error creating student:', error);
    throw error;
  }
};

// Update an existing student
export const updateStudent = async (id, studentData) => {
  try {
    const response = await api.put(`/students/${id}/`, studentData);
    return response.data;
  } catch (error) {
    console.error(`Error updating student ${id}:`, error);
    throw error;
  }
};

// Delete a student
export const deleteStudent = async (id) => {
  try {
    await api.delete(`/students/${id}/`);
  } catch (error) {
    console.error(`Error deleting student ${id}:`, error);
    throw error;
  }
};
