import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const AdminDashboard = () => {
  const { user, logout } = useAuth();
  const [allVideos, setAllVideos] = useState([]);
  const navigate = useNavigate();

  useEffect(() => {
    if (!user || user.role !== 'admin') {
      navigate('/dashboard');
      return;
    }
    fetchAllVideos();
  }, [user]);

  const fetchAllVideos = async () => {
    try {
      const response = await axios.get(`http://localhost:8000/videos/admin/all`);
      setAllVideos(response.data);
    } catch (error) {
      console.error('Error fetching all videos', error);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  const duplicates = allVideos.filter(v => v.status === 'duplicate');

  return (
    <div className="container py-5 animate-fade-in">
      <div className="glass-panel p-4 mb-5 d-flex justify-content-between align-items-center" style={{ borderLeft: '4px solid var(--accent)' }}>
        <div>
          <h2 className="mb-0 text-gradient">System Administrator</h2>
          <p className="text-muted mb-0">Homomorphic Encryption Monitoring</p>
        </div>
        <div>
          <button className="btn btn-outline-glow me-3" onClick={() => navigate('/dashboard')}>
            User Dashboard
          </button>
          <button className="btn btn-outline-danger" onClick={handleLogout}>Logout</button>
        </div>
      </div>

      <div className="row g-4 mb-5">
        <div className="col-md-4">
          <div className="glass-panel text-center p-4 h-100" style={{ background: 'linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(30, 41, 59, 0.8))' }}>
            <h5 className="text-muted mb-3">Total Videos Scanned</h5>
            <h2 className="display-4 fw-bold text-gradient mb-0">{allVideos.length}</h2>
          </div>
        </div>
        <div className="col-md-4">
          <div className="glass-panel text-center p-4 h-100" style={{ background: 'linear-gradient(135deg, rgba(16, 185, 129, 0.2), rgba(30, 41, 59, 0.8))' }}>
            <h5 className="text-muted mb-3">Clean Videos</h5>
            <h2 className="display-4 fw-bold text-success mb-0">{allVideos.filter(v => v.status === 'clean').length}</h2>
          </div>
        </div>
        <div className="col-md-4">
          <div className="glass-panel text-center p-4 h-100" style={{ background: 'linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(30, 41, 59, 0.8))' }}>
            <h5 className="text-muted mb-3">Actionable Duplicates</h5>
            <h2 className="display-4 fw-bold text-danger mb-0">{duplicates.length}</h2>
          </div>
        </div>
      </div>

      <div className="glass-panel p-4 mb-5" style={{ background: 'rgba(239, 68, 68, 0.05)', border: '1px solid rgba(239, 68, 68, 0.2)' }}>
        <h4 className="mb-4 text-danger d-flex align-items-center">
          <i className="bi bi-exclamation-triangle-fill me-2"></i> Duplicate Detection Reports
        </h4>
        <div className="table-responsive">
          <table className="table table-hover table-borderless">
            <thead className="table-dark rounded">
              <tr>
                <th className="rounded-start ps-3">Video Title (Duplicate)</th>
                <th>Uploader ID</th>
                <th>Matched Reference ID</th>
                <th>Similarity Score</th>
                <th className="rounded-end">Date Flagged</th>
              </tr>
            </thead>
            <tbody>
              {duplicates.length === 0 ? (
                <tr><td colSpan="5" className="text-center py-4 text-muted">No duplicates detected in the system</td></tr>
              ) : (
                duplicates.map((vid) => (
                  <tr key={vid.id} style={{ background: 'rgba(239, 68, 68, 0.1)' }}>
                    <td className="ps-3 fw-medium">{vid.title}</td>
                    <td><small className="font-monospace text-muted">{vid.owner_id}</small></td>
                    <td><small className="font-monospace text-muted">{vid.duplicate_of}</small></td>
                    <td><strong className="text-danger">{(vid.similarity_score * 100).toFixed(2)}%</strong></td>
                    <td><small>{new Date(vid.created_at).toLocaleString()}</small></td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="glass-panel p-4">
        <h4 className="mb-4 d-flex align-items-center">
          <i className="bi bi-collection-play me-2"></i> Global Video Registry
        </h4>
        <div className="table-responsive">
          <table className="table table-hover table-borderless">
            <thead className="table-dark rounded">
              <tr>
                <th className="rounded-start ps-3">Video ID</th>
                <th>Title</th>
                <th>Owner ID</th>
                <th>Status</th>
                <th className="rounded-end">S3 Bucket Reg.</th>
              </tr>
            </thead>
            <tbody>
              {allVideos.length === 0 ? (
                <tr><td colSpan="5" className="text-center py-4 text-muted">Global registry empty</td></tr>
              ) : (
                allVideos.map((vid) => (
                  <tr key={vid.id}>
                    <td className="ps-3"><small className="font-monospace text-muted">{vid.id.substring(0, 8)}...</small></td>
                    <td className="fw-medium">{vid.title}</td>
                    <td><small className="font-monospace text-muted">{vid.owner_id.substring(0, 8)}...</small></td>
                    <td>
                      <span className={`badge ${vid.status === 'clean' ? 'bg-success' : vid.status === 'duplicate' ? 'bg-danger' : 'bg-warning'}`}>
                        {vid.status.toUpperCase()}
                      </span>
                    </td>
                    <td>
                      <a href={vid.s3_url} target="_blank" rel="noopener noreferrer" className="btn btn-sm btn-outline-info rounded-pill px-3">View S3 URI</a>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;
