import api from './api';

// Get attendance records with optional filters
export const getAttendance = async (params = {}) => {
  try {
    const response = await api.get('/attendance/', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching attendance records:', error);
    throw error;
  }
};

// Mark attendance for multiple students
export const markAttendance = async (attendanceData) => {
  try {
    const response = await api.post('/attendance/mark/', attendanceData);
    return response.data;
  } catch (error) {
    console.error('Error marking attendance:', error);
    throw error;
  }
};

// Get attendance statistics
export const getAttendanceStats = async (params = {}) => {
  try {
    const response = await api.get('/attendance/stats/', { params });
    return response.data;
  } catch (error) {
    console.error('Error fetching attendance statistics:', error);
    throw error;
  }
};

// Get attendance for a specific student
export const getStudentAttendance = async (studentId, params = {}) => {
  try {
    const response = await api.get(`/attendance/student/${studentId}/`, { params });
    return response.data;
  } catch (error) {
    console.error(`Error fetching attendance for student ${studentId}:`, error);
    throw error;
  }
};

// Export attendance data
export const exportAttendance = async (params = {}) => {
  try {
    const response = await api.get('/attendance/export/', {
      params,
      responseType: 'blob', // Important for file downloads
    });
    return response.data;
  } catch (error) {
    console.error('Error exporting attendance:', error);
    throw error;
  }
};
