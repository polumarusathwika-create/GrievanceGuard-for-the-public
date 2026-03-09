import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Navbar from './components/Navbar';
import CitizenForm from './components/CitizenForm';
import TrackComplaint from './components/TrackComplaint';
import AdminLogin from './components/AdminLogin';
import AdminDashboard from './components/AdminDashboard';
import './styles/App.css';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [currentLanguage, setCurrentLanguage] = useState('en');

  useEffect(() => {
    // Check if admin is logged in
    const admin = localStorage.getItem('admin');
    if (admin) {
      setIsAuthenticated(true);
    }
  }, []);

  return (
    <Router>
      <div className="App">
        <Toaster position="top-right" />
        <Navbar 
          currentLanguage={currentLanguage} 
          setCurrentLanguage={setCurrentLanguage}
          isAuthenticated={isAuthenticated}
          setIsAuthenticated={setIsAuthenticated}
        />
        
        <Routes>
          <Route path="/" element={<CitizenForm language={currentLanguage} />} />
          <Route path="/track" element={<TrackComplaint language={currentLanguage} />} />
          <Route path="/admin/login" element={<AdminLogin setIsAuthenticated={setIsAuthenticated} />} />
          <Route 
            path="/admin/dashboard/*" 
            element={isAuthenticated ? <AdminDashboard /> : <Navigate to="/admin/login" />} 
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;