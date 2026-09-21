import React from 'react';
import { Link } from 'react-router-dom';
import UploadForm from '../components/UploadForm';

export default function Upload() {
  return (
    <div>
      <div style={{ marginBottom: '1.5rem' }}>
        <Link to="/dashboard" className="btn btn-secondary">
          ← Back to Dashboard
        </Link>
      </div>
      <UploadForm />
    </div>
  );
}
