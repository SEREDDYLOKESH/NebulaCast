import React from 'react';
import { Link } from 'react-router-dom';

function formatBytes(bytes, decimals = 2) {
  if (!bytes || bytes === 0) return '0 Bytes';
  const k = 1024;
  const dm = decimals < 0 ? 0 : decimals;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return parseFloat((bytes / Math.pow(k, i)).toFixed(dm)) + ' ' + sizes[i];
}

function formatDate(dateString) {
  if (!dateString) return '';
  const date = new Date(dateString);
  return date.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: 'short',
    year: 'numeric'
  });
}

export default function VideoCard({ video, onDeleteClick }) {
  return (
    <div className="video-card">
      <div className="video-thumbnail-placeholder">
        <div className="video-thumbnail-icon">
          <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
            <polygon points="5 3 19 12 5 21 5 3" />
          </svg>
        </div>
        <span className="video-badge">{formatBytes(video.size)}</span>
      </div>

      <div className="video-card-body">
        <div>
          <h3 className="video-title" title={video.title}>{video.title}</h3>
          <div className="video-meta">
            <span>📄 {video.filename}</span>
            <span>📅 {formatDate(video.created_at)}</span>
          </div>
        </div>

        <div className="video-card-actions">
          <Link to={`/watch/${video.id}`} className="btn btn-primary">
            ▶ Watch
          </Link>
          <button
            onClick={() => onDeleteClick(video)}
            className="btn btn-outline-danger"
          >
            🗑 Delete
          </button>
        </div>
      </div>
    </div>
  );
}
