import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { api } from '../services/api';

function formatBytes(bytes, decimals = 2) {
  if (!bytes || bytes === 0) return '0 Bytes';
  const k = 1024;
  const dm = decimals < 0 ? 0 : decimals;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

export default function VideoPlayer({ video }) {
  const [loadError, setLoadError] = useState(false);
  const streamUrl = api.getVideoStreamUrl(video.id);

  return (
    <div className="player-page">
      <div style={{ marginBottom: '1.25rem' }}>
        <Link to="/dashboard" className="btn btn-secondary">
          ← Back to Dashboard
        </Link>
      </div>

      <div className="player-wrapper">
        {loadError ? (
          <div style={{ padding: '4rem 2rem', textAlign: 'center', color: '#f87171' }}>
            <div style={{ fontSize: '2.5rem', marginBottom: '1rem' }}>⚠️</div>
            <h3>Unable to play video stream</h3>
            <p style={{ color: 'var(--text-muted)' }}>The video file could not be loaded from the backend.</p>
          </div>
        ) : (
          <video
            controls
            autoPlay
            playsInline
            src={streamUrl}
            onError={() => setLoadError(true)}
          >
            Your browser does not support the video tag.
          </video>
        )}
      </div>

      <div className="player-details">
        <h1>{video.title}</h1>
        <div className="meta-grid">
          <div className="meta-item">
            <span>Original Filename</span>
            <span>{video.filename}</span>
          </div>
          <div className="meta-item">
            <span>File Size</span>
            <span>{formatBytes(video.size)}</span>
          </div>
          <div className="meta-item">
            <span>MIME Type</span>
            <span>{video.content_type}</span>
          </div>
          <div className="meta-item">
            <span>Storage Key</span>
            <span style={{ fontSize: '0.8rem', fontFamily: 'monospace' }}>{video.storage_key}</span>
          </div>
        </div>
      </div>
    </div>
  );
}
