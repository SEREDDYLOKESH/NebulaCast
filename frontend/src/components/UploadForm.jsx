import React, { useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { api } from '../services/api';

export default function UploadForm() {
  const [title, setTitle] = useState('');
  const [file, setFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [statusMessage, setStatusMessage] = useState(null);
  const [errorMessage, setErrorMessage] = useState(null);
  const fileInputRef = useRef(null);
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    if (e.target.files && e.target.files[0]) {
      const selectedFile = e.target.files[0];
      setFile(selectedFile);
      if (!title) {
        // Default title to filename without extension
        const cleanName = selectedFile.name.replace(/\.[^/.]+$/, "");
        setTitle(cleanName);
      }
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setErrorMessage(null);
    setStatusMessage(null);

    if (!title.trim()) {
      setErrorMessage('Please enter a video title');
      return;
    }

    if (!file) {
      setErrorMessage('Please select a video file (.mp4, .webm, .mov)');
      return;
    }

    try {
      setIsUploading(true);
      setStatusMessage('Uploading video to cloud backend...');
      await api.uploadVideo(title, file);
      setStatusMessage('Upload successful! Redirecting to Dashboard...');
      setTimeout(() => {
        navigate('/dashboard');
      }, 1200);
    } catch (err) {
      setErrorMessage(err.message || 'Upload failed. Please check file format and size.');
      setIsUploading(false);
    }
  };

  return (
    <div className="card" style={{ maxWidth: '600px', margin: '0 auto' }}>
      <h2 style={{ marginBottom: '1.5rem', fontSize: '1.5rem' }}>Upload New Video</h2>

      {errorMessage && <div className="alert alert-error">⚠️ {errorMessage}</div>}
      {statusMessage && <div className="alert alert-success">✅ {statusMessage}</div>}

      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label className="form-label">Video Title</label>
          <input
            type="text"
            className="form-input"
            placeholder="e.g. Capstone Project Demonstration"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            disabled={isUploading}
            required
          />
        </div>

        <div className="form-group">
          <label className="form-label">Video File (.mp4, .webm, .mov)</label>
          <div
            className="file-dropzone"
            onClick={() => fileInputRef.current && fileInputRef.current.click()}
          >
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileChange}
              accept="video/mp4,video/webm,video/quicktime"
              style={{ display: 'none' }}
              disabled={isUploading}
            />
            <div style={{ fontSize: '2.5rem', marginBottom: '0.5rem' }}>📹</div>
            {file ? (
              <div>
                <p style={{ fontWeight: 600, color: '#fff' }}>{file.name}</p>
                <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                  {(file.size / (1024 * 1024)).toFixed(2)} MB
                </p>
              </div>
            ) : (
              <div>
                <p style={{ fontWeight: 500, color: 'var(--text-main)' }}>Click to select video</p>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-dim)' }}>Supported: MP4, WebM, MOV (Max 100MB)</p>
              </div>
            )}
          </div>
        </div>

        <button
          type="submit"
          className="btn btn-primary"
          style={{ width: '100%', padding: '0.85rem' }}
          disabled={isUploading}
        >
          {isUploading ? (
            <>
              <span className="spinner"></span>
              Uploading Video...
            </>
          ) : (
            'Upload Video'
          )}
        </button>
      </form>
    </div>
  );
}
