import React from 'react';
import { Link } from 'react-router-dom';
import VideoCard from './VideoCard';

export default function VideoList({ videos, onDeleteClick }) {
  if (!videos || videos.length === 0) {
    return (
      <div className="empty-state">
        <div style={{ fontSize: '3rem', marginBottom: '1rem' }}>🎬</div>
        <h3>No Videos Found</h3>
        <p>You haven't uploaded any videos yet. Start by uploading your first video!</p>
        <Link to="/upload" className="btn btn-primary">
          + Upload Video Now
        </Link>
      </div>
    );
  }

  return (
    <div className="video-grid">
      {videos.map((video) => (
        <VideoCard key={video.id} video={video} onDeleteClick={onDeleteClick} />
      ))}
    </div>
  );
}
