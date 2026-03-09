import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { FaHome, FaSearch, FaUserShield, FaSignOutAlt } from 'react-icons/fa';
import toast from 'react-hot-toast';
import { adminLogout } from '../services/api';

const Navbar = ({ currentLanguage, setCurrentLanguage, isAuthenticated, setIsAuthenticated }) => {
  const navigate = useNavigate();

  const languages = [
    { code: 'en', name: 'English' },
    { code: 'hi', name: 'हिन्दी' },
    { code: 'ta', name: 'தமிழ்' },
    { code: 'te', name: 'తెలుగు' },
    { code: 'bn', name: 'বাংলা' },
  ];

  const handleLogout = async () => {
    try {
      await adminLogout();
      setIsAuthenticated(false);
      toast.success('Logged out successfully');
      navigate('/');
    } catch (error) {
      toast.error('Logout failed');
    }
  };

  return (
    <nav className="navbar">
      <div className="nav-container">
        <Link to="/" className="nav-logo">
          <img src="/logo.png" alt="Logo" height="40" />
          <span>Public Grievance System</span>
        </Link>

        <div className="nav-menu">
          <Link to="/" className="nav-link">
            <FaHome /> File Complaint
          </Link>
          
          <Link to="/track" className="nav-link">
            <FaSearch /> Track Complaint
          </Link>

          {!isAuthenticated ? (
            <Link to="/admin/login" className="nav-link">
              <FaUserShield /> Admin Login
            </Link>
          ) : (
            <>
              <Link to="/admin/dashboard" className="nav-link">
                Dashboard
              </Link>
              <button onClick={handleLogout} className="nav-link logout-btn">
                <FaSignOutAlt /> Logout
              </button>
            </>
          )}

          <select 
            className="language-select"
            value={currentLanguage}
            onChange={(e) => setCurrentLanguage(e.target.value)}
          >
            {languages.map(lang => (
              <option key={lang.code} value={lang.code}>
                {lang.name}
              </option>
            ))}
          </select>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;