import React, { useState } from 'react';
import { FaSearch, FaCheckCircle, FaClock, FaExclamationTriangle } from 'react-icons/fa';
import toast from 'react-hot-toast';
import { trackComplaint } from '../services/api';

const TrackComplaint = () => {
  const [trackingId, setTrackingId] = useState('');
  const [complaint, setComplaint] = useState(null);
  const [loading, setLoading] = useState(false);
  const [searched, setSearched] = useState(false);

  const handleSearch = async (e) => {
    e.preventDefault();
    
    if (!trackingId) {
      toast.error('Please enter a tracking ID');
      return;
    }

    setLoading(true);
    setSearched(true);
    
    try {
      const response = await trackComplaint(trackingId);
      if (response.success) {
        setComplaint(response.complaint);
      } else {
        setComplaint(null);
      }
    } catch (error) {
      setComplaint(null);
    } finally {
      setLoading(false);
    }
  };

  const getStatusIcon = (status) => {
    switch(status?.toLowerCase()) {
      case 'resolved':
        return <FaCheckCircle className="status-icon resolved" />;
      case 'in progress':
        return <FaClock className="status-icon in-progress" />;
      default:
        return <FaExclamationTriangle className="status-icon pending" />;
    }
  };

  const getPriorityClass = (priority) => {
    switch(priority?.toLowerCase()) {
      case 'high':
        return 'priority-high';
      case 'medium':
        return 'priority-medium';
      default:
        return 'priority-low';
    }
  };

  return (
    <div className="track-container">
      <h1>Track Your Complaint</h1>
      <p className="track-subtitle">Enter your tracking ID to check the status</p>

      <form onSubmit={handleSearch} className="track-form">
        <input
          type="text"
          value={trackingId}
          onChange={(e) => setTrackingId(e.target.value.toUpperCase())}
          placeholder="Enter Tracking ID (e.g., ABC12345)"
          maxLength="8"
          className="track-input"
        />
        <button type="submit" className="track-btn" disabled={loading}>
          <FaSearch /> {loading ? 'Searching...' : 'Track'}
        </button>
      </form>

      {searched && !loading && (
        <div className="track-result">
          {complaint ? (
            <div className="complaint-details">
              <div className="complaint-header">
                <h2>Complaint Details</h2>
                <div className="status-badge">
                  {getStatusIcon(complaint.status)}
                  <span>Status: {complaint.status}</span>
                </div>
              </div>

              <div className="details-grid">
                <div className="detail-item">
                  <label>Tracking ID</label>
                  <p>{complaint.id}</p>
                </div>
                
                <div className="detail-item">
                  <label>Title</label>
                  <p>{complaint.title}</p>
                </div>

                <div className="detail-item full-width">
                  <label>Description</label>
                  <p>{complaint.description}</p>
                </div>

                <div className="detail-item">
                  <label>Department</label>
                  <p>{complaint.department}</p>
                </div>

                <div className="detail-item">
                  <label>Category</label>
                  <p>{complaint.category}</p>
                </div>

                <div className="detail-item">
                  <label>Priority</label>
                  <p className={getPriorityClass(complaint.priority)}>
                    {complaint.priority}
                  </p>
                </div>

                <div className="detail-item">
                  <label>Filed On</label>
                  <p>{complaint.created_at}</p>
                </div>

                <div className="detail-item">
                  <label>Location</label>
                  <p>{complaint.location || 'Not provided'}</p>
                </div>
              </div>

              <div className="timeline">
                <h3>Status Timeline</h3>
                <div className="timeline-steps">
                  <div className={`step ${complaint.status !== 'Pending' ? 'completed' : 'active'}`}>
                    <div className="step-dot"></div>
                    <div className="step-content">
                      <h4>Submitted</h4>
                      <p>{complaint.created_at}</p>
                    </div>
                  </div>
                  
                  <div className={`step ${complaint.status === 'In Progress' ? 'active' : ''} ${complaint.status === 'Resolved' ? 'completed' : ''}`}>
                    <div className="step-dot"></div>
                    <div className="step-content">
                      <h4>Under Review</h4>
                      <p>In progress</p>
                    </div>
                  </div>
                  
                  <div className={`step ${complaint.status === 'Resolved' ? 'completed' : ''}`}>
                    <div className="step-dot"></div>
                    <div className="step-content">
                      <h4>Resolved</h4>
                      <p>{complaint.status === 'Resolved' ? 'Completed' : 'Pending'}</p>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          ) : (
            <div className="not-found">
              <FaExclamationTriangle className="not-found-icon" />
              <h3>Complaint Not Found</h3>
              <p>No complaint found with the tracking ID: {trackingId}</p>
              <p>Please check the ID and try again.</p>
            </div>
          )}
        </div>
      )}
    </div>
  );
};

export default TrackComplaint;