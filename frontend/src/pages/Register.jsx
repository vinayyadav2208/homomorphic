import React, { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { useNavigate, Link } from 'react-router-dom';

const Register = () => {
  const [username, setUsername] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    const success = await register(username, email, password);
    if (success) {
      navigate('/dashboard');
    } else {
      setError('Registration failed. Username might be taken.');
    }
  };

  return (
    <div className="container min-vh-100 d-flex align-items-center justify-content-center py-5">
      <div className="col-md-6 col-lg-5 animate-fade-in">
        <div className="glass-panel p-5">
          <div className="text-center mb-5">
            <h2 className="display-5 text-gradient">Create Account</h2>
            <p className="text-muted">Join the secure HE Video Platform</p>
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
                placeholder="Choose a username"
                required 
              />
            </div>
            <div className="mb-4">
              <label className="form-label">Email</label>
              <input 
                type="email" 
                className="form-control form-control-lg px-4" 
                value={email} 
                onChange={(e) => setEmail(e.target.value)} 
                placeholder="name@example.com"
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
                placeholder="Create a strong password"
                required 
              />
            </div>
            <button type="submit" className="btn btn-gradient w-100 btn-lg mb-4">
              Register Account
            </button>
          </form>
          
          <p className="text-center mb-0 mt-4" style={{ color: 'var(--text-muted)' }}>
            Already have an account? <Link to="/login" className="text-gradient font-weight-bold text-decoration-none">Login</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default Register;
