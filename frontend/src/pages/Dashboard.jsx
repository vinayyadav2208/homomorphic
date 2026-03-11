import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';

const Dashboard = () => {
  const { user, logout } = useAuth();
  const [videos, setVideos] = useState([]);
  const [file, setFile] = useState(null);
  const [title, setTitle] = useState('');
  const [uploading, setUploading] = useState(false);
  const navigate = useNavigate();

  useEffect(() => {
    if (!user) {
      navigate('/login');
      return;
    }
    fetchVideos();
  }, [user]);

  // Auto-refresh while any video is still processing
  useEffect(() => {
    const hasProcessing = videos.some(v => v.status === 'processing');
    if (!hasProcessing) return;
    const interval = setInterval(() => {
      fetchVideos();
    }, 3000);
    return () => clearInterval(interval);
  }, [videos]);

  const fetchVideos = async () => {
    try {
      const response = await axios.get(`http://localhost:8000/videos/user/${user.id}`);
      setVideos(response.data);
    } catch (error) {
      console.error('Error fetching videos', error);
    }
  };

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file || !title) return;

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', title);
    formData.append('owner_id', user.id);

    setUploading(true);
    try {
      await axios.post('http://localhost:8000/videos/upload', formData);
      setTitle('');
      setFile(null);
      fetchVideos();
    } catch (error) {
      console.error('Upload failed', error);
      alert('Upload failed');
    } finally {
      setUploading(false);
    }
  };

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <div className="container py-5 animate-fade-in">
      <div className="glass-panel p-4 mb-5 d-flex justify-content-between align-items-center">
        <div>
          <h2 className="mb-0 text-gradient">Welcome, {user?.username}</h2>
          <p className="text-muted mb-0">Secure Video Dashboard</p>
        </div>
        <div>
          {user?.role === 'admin' && (
            <button className="btn btn-outline-glow me-3" onClick={() => navigate('/admin')}>
              <i className="bi bi-shield-lock me-2"></i> Admin Panel
            </button>
          )}
          <button className="btn btn-outline-danger" onClick={handleLogout}>Logout</button>
        </div>
      </div>

      <div className="row g-5">
        <div className="col-lg-4">
          <div className="glass-panel p-4 h-100">
            <h4 className="mb-4">Upload Video</h4>
            <form onSubmit={handleUpload}>
              <div className="mb-4">
                <label className="form-label">Video Title</label>
                <input 
                  type="text" 
                  className="form-control" 
                  placeholder="e.g. My Presentation" 
                  value={title}
                  onChange={(e) => setTitle(e.target.value)}
                  required 
                />
              </div>
              <div className="mb-4">
                <label className="form-label">Video File</label>
                <input 
                  type="file" 
                  className="form-control" 
                  accept="video/*"
                  onChange={(e) => setFile(e.target.files[0])}
                  required 
                />
              </div>
              <button type="submit" className="btn btn-gradient w-100" disabled={uploading}>
                {uploading ? (
                  <span><span className="spinner-border spinner-border-sm me-2" role="status" aria-hidden="true"></span> Encrypting...</span>
                ) : 'Secure Upload & Encrypt'}
              </button>
            </form>
          </div>
        </div>

        <div className="col-lg-8">
          <div className="glass-panel p-4 h-100">
            <h4 className="mb-4">Your Secured Videos</h4>
            <div className="table-responsive">
              <table className="table table-hover table-borderless">
                <thead className="table-dark rounded">
                  <tr>
                    <th className="rounded-start ps-3">Title</th>
                    <th>Filename</th>
                    <th>Date</th>
                    <th>Status</th>
                    <th className="rounded-end">Similarity Score</th>
                  </tr>
                </thead>
                <tbody>
                  {videos.length === 0 ? (
                    <tr><td colSpan="5" className="text-center py-4 text-muted">No videos uploaded yet</td></tr>
                  ) : (
                    videos.map((vid) => (
                      <tr key={vid.id}>
                        <td className="ps-3 fw-medium">{vid.title}</td>
                        <td className="text-muted"><small>{vid.filename}</small></td>
                        <td><small>{new Date(vid.created_at).toLocaleDateString()}</small></td>
                        <td>
                          <span className={`badge ${vid.status === 'clean' ? 'bg-success' : vid.status === 'duplicate' ? 'bg-danger' : 'bg-warning'}`}>
                            {vid.status.toUpperCase()}
                          </span>
                        </td>
                        <td>{vid.similarity_score ? <strong className={vid.status==='duplicate'?'text-danger':''}>{(vid.similarity_score * 100).toFixed(2)}%</strong> : <span className="text-muted">-</span>}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
