import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
console.log('API Backend URL:', API_BASE_URL);

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const uploadPDF = async (file) => {
  try {
    const formData = new FormData();
    formData.append('file', file);

    console.log('Uploading to:', `${API_BASE_URL}/api/upload`);
    console.log('File:', file.name, file.type, file.size);

    const response = await axios.post(`${API_BASE_URL}/api/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      timeout: 30000, // 30 second timeout
    });

    return response.data;
  } catch (error) {
    console.error('Upload error:', error);
    if (error.response) {
      // Server responded with error
      console.error('Response error:', error.response.status, error.response.data);
      throw new Error(error.response.data.error || 'Upload failed');
    } else if (error.request) {
      // No response from server
      console.error('No response from server:', error.request);
      throw new Error('Cannot reach server. Please check if backend is running on port 8000.');
    } else {
      // Other error
      console.error('Error:', error.message);
      throw error;
    }
  }
};

export const getPageImage = (filename, pageNum) => {
  return `${API_BASE_URL}/api/pdf/${filename}/page/${pageNum}`;
};

export const analyzePage = async (filename, pageNum, useCustomOCR = false) => {
  const response = await api.post(`/api/pdf/${filename}/page/${pageNum}/analyze`, {
    use_custom_ocr: useCustomOCR,
  });

  return response.data;
};

export const saveEditedPDF = async (filename, edits) => {
  const response = await api.post(`/api/pdf/${filename}/save`, {
    edits,
  }, {
    responseType: 'blob',
  });

  // Create download link
  const url = window.URL.createObjectURL(new Blob([response.data]));
  const link = document.createElement('a');
  link.href = url;
  link.setAttribute('download', `edited_${filename}`);
  document.body.appendChild(link);
  link.click();
  link.remove();
  window.URL.revokeObjectURL(url);

  return true;
};

export const healthCheck = async () => {
  const response = await api.get('/api/health');
  return response.data;
};

export default api;
