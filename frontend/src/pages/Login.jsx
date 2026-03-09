import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const success = await login(username, password);
    if (success) {
      navigate('/dashboard');
    } else {
      setError('Invalid username or password');
    }
  };

  return (
    <div className="container min-vh-100 d-flex align-items-center justify-content-center">
      <div className="col-md-6 col-lg-5 animate-fade-in">
        <div className="glass-panel p-5">
          <div className="text-center mb-5">
            <h2 className="display-5 text-gradient">Welcome Back</h2>
            <p className="text-muted">Secure video protection system</p>
          </div>
          
          {error && <div className="alert mb-4">{error}</div>}
          
          <form onSubmit={handleSubmit}>
            <div className="mb-4">
              <label className="form-label">Username</label>
              <input 
                type="text" 
                className="form-control form-control-lg px-4" 
                value={username} 
                onChange={(e) => setUsername(e.target.value)} 
                placeholder="Enter your username"
                required 
              />
            </div>
            <div className="mb-5">
              <label className="form-label">Password</label>
              <input 
                type="password" 
                className="form-control form-control-lg px-4" 
                value={password} 
                onChange={(e) => setPassword(e.target.value)} 
                placeholder="••••••••"
                required 
              />
            </div>
            <button type="submit" className="btn btn-gradient w-100 btn-lg mb-4">
              Sign In to Dashboard
            </button>
          </form>
          
          <p className="text-center mb-0 mt-4" style={{ color: 'var(--text-muted)' }}>
            Don't have an account? <Link to="/register" className="text-gradient font-weight-bold text-decoration-none">Register here</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Login;
