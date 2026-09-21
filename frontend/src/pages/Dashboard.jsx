import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { api } from '../services/api';
import VideoList from '../components/VideoList';
import ConfirmModal from '../components/ConfirmModal';

export default function Dashboard() {
  const { user } = useAuth();
  const [videos, setVideos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [videoToDelete, setVideoToDelete] = useState(null);
  const [isDeleting, setIsDeleting] = useState(false);

  const fetchVideos = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await api.getVideos();
      setVideos(data);
    } catch (err) {
      setError(err.message || 'Failed to load videos');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchVideos();
  }, []);

  const handleDeleteClick = (video) => {
    setVideoToDelete(video);
  };

  const handleConfirmDelete = async () => {
    if (!videoToDelete) return;
    try {
      setIsDeleting(true);
      await api.deleteVideo(videoToDelete.id);
      setVideoToDelete(null);
      await fetchVideos();
    } catch (err) {
      alert(`Delete failed: ${err.message}`);
    } finally {
      setIsDeleting(false);
    }
  };

  return (
    <div>
      <div className="dashboard-header">
        <div>
          <h1>Welcome, {user?.username}!</h1>
          <p>Manage and stream your cloud-hosted videos.</p>
        </div>
        <Link to="/upload" className="btn btn-primary">
          + Upload Video
        </Link>
      </div>

      {error && <div className="alert alert-error">⚠️ {error}</div>}

      <div style={{ marginBottom: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
        <h2 style={{ fontSize: '1.4rem' }}>My Videos ({videos.length})</h2>
        <button onClick={fetchVideos} className="btn btn-secondary" style={{ padding: '0.4rem 0.8rem', fontSize: '0.85rem' }}>
          🔄 Refresh
        </button>
      </div>

      {loading ? (
        <div style={{ textAlign: 'center', padding: '3rem' }}>
          <div className="spinner" style={{ width: '30px', height: '30px' }}></div>
          <p style={{ marginTop: '1rem', color: 'var(--text-muted)' }}>Loading your videos...</p>
        </div>
      ) : (
        <VideoList videos={videos} onDeleteClick={handleDeleteClick} />
      )}

      <ConfirmModal
        isOpen={Boolean(videoToDelete)}
        title="Delete Video"
        message={`Are you sure you want to delete "${videoToDelete?.title}"? This will permanently remove the file from storage and database.`}
        onConfirm={handleConfirmDelete}
        onCancel={() => setVideoToDelete(null)}
        confirmText={isDeleting ? "Deleting..." : "Yes, Delete"}
      />
    </div>
  );
}
