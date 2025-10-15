import React, { useState } from 'react';
import { uploadPDF } from '../services/api';
import './FileUpload.css';

function FileUpload({ onUploadSuccess }) {
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState(null);

  const handleDragOver = (e) => {
    e.preventDefault();
    setIsDragging(true);
  };

  const handleDragLeave = () => {
    setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);

    const files = e.dataTransfer.files;
    if (files.length > 0) {
      handleFile(files[0]);
    }
  };

  const handleFileInput = (e) => {
    const files = e.target.files;
    if (files.length > 0) {
      handleFile(files[0]);
    }
  };

  const handleFile = async (file) => {
    // Validate file type
    if (file.type !== 'application/pdf') {
      setError('Please upload a PDF file');
      return;
    }

    // Validate file size (50MB max)
    if (file.size > 50 * 1024 * 1024) {
      setError('File size must be less than 50MB');
      return;
    }

    setError(null);
    setIsUploading(true);

    try {
      const response = await uploadPDF(file);

      if (response.success) {
        onUploadSuccess(response.filename, response.metadata);
      } else {
        setError(response.error || 'Upload failed');
      }
    } catch (err) {
      console.error('Upload error in component:', err);
      setError(err.message || 'Failed to upload file. Check console for details.');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="file-upload-container">
      <div
        className={`drop-zone ${isDragging ? 'dragging' : ''}`}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        onDrop={handleDrop}
      >
        <div className="upload-icon">
          <svg width="80" height="80" viewBox="0 0 24 24" fill="none" stroke="currentColor">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            <polyline points="17 8 12 3 7 8" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
            <line x1="12" y1="3" x2="12" y2="15" strokeWidth="2" strokeLinecap="round"/>
          </svg>
        </div>

        <h2>Upload PDF Document</h2>
        <p>Drag and drop your PDF file here, or click to browse</p>

        <input
          type="file"
          accept=".pdf"
          onChange={handleFileInput}
          id="file-input"
          className="file-input"
        />

        <label htmlFor="file-input" className="upload-button">
          {isUploading ? 'Uploading...' : 'Choose File'}
        </label>

        {error && <div className="error-message">{error}</div>}

        <div className="file-info">
          <p>Maximum file size: 50MB</p>
          <p>Supported format: PDF</p>
        </div>
      </div>
    </div>
  );
}

export default FileUpload;
