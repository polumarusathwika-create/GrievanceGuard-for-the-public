import React, { useState } from 'react';
import { FaUpload, FaMapMarkerAlt, FaCheckCircle } from 'react-icons/fa';
import toast from 'react-hot-toast';
import { submitComplaint } from '../services/api';

const CitizenForm = ({ language }) => {
  const [formData, setFormData] = useState({
    name: '',
    mobile: '',
    title: '',
    description: '',
    department: 'Other',
    location: '',
  });
  
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [trackingId, setTrackingId] = useState('');

  const departments = [
    'Municipal Corporation',
    'Electricity Board',
    'Water Supply',
    'Police Department',
    'Health Department',
    'Education Department',
    'Transport Department',
    'Other'
  ];

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile && selectedFile.size > 5 * 1024 * 1024) {
      toast.error('File size should be less than 5MB');
      return;
    }
    setFile(selectedFile);
  };

  const getLocation = () => {
    if (navigator.geolocation) {
      toast.loading('Getting your location...');
      navigator.geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;
          setFormData({
            ...formData,
            location: `${latitude}, ${longitude}`
          });
          toast.dismiss();
          toast.success('Location captured!');
        },
        (error) => {
          toast.dismiss();
          toast.error('Unable to get location. Please enter manually.');
        }
      );
    } else {
      toast.error('Geolocation not supported');
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    
    // Validation
    if (!formData.mobile || formData.mobile.length !== 10) {
      toast.error('Please enter a valid 10-digit mobile number');
      return;
    }
    
    if (!formData.title || !formData.description) {
      toast.error('Please fill all required fields');
      return;
    }

    setLoading(true);
    
    const submitData = new FormData();
    Object.keys(formData).forEach(key => {
      submitData.append(key, formData[key]);
    });
    
    if (file) {
      submitData.append('attachment', file);
    }

    try {
      const response = await submitComplaint(submitData);
      if (response.success) {
        setTrackingId(response.tracking_id);
        setSubmitted(true);
        toast.success('Complaint submitted successfully!');
        
        // Reset form
        setFormData({
          name: '',
          mobile: '',
          title: '',
          description: '',
          department: 'Other',
          location: '',
        });
        setFile(null);
      }
    } catch (error) {
      toast.error('Failed to submit complaint');
    } finally {
      setLoading(false);
    }
  };

  if (submitted) {
    return (
      <div className="form-container success-container">
        <FaCheckCircle className="success-icon" />
        <h2>Complaint Submitted Successfully!</h2>
        <div className="tracking-info">
          <p>Your Tracking ID:</p>
          <h3>{trackingId}</h3>
          <p>Please save this ID to track your complaint status.</p>
        </div>
        <button 
          className="btn-primary"
          onClick={() => setSubmitted(false)}
        >
          File Another Complaint
        </button>
      </div>
    );
  }

  return (
    <div className="form-container">
      <h1>File a Public Grievance</h1>
      <p className="form-subtitle">Your voice matters. Report issues affecting your community.</p>
      
      <form onSubmit={handleSubmit} className="complaint-form">
        <div className="form-row">
          <div className="form-group">
            <label>Full Name (Optional)</label>
            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="Enter your name"
            />
          </div>
          
          <div className="form-group">
            <label>Mobile Number *</label>
            <input
              type="tel"
              name="mobile"
              value={formData.mobile}
              onChange={handleChange}
              placeholder="10-digit mobile number"
              pattern="[0-9]{10}"
              maxLength="10"
              required
            />
          </div>
        </div>

        <div className="form-group">
          <label>Complaint Title *</label>
          <input
            type="text"
            name="title"
            value={formData.title}
            onChange={handleChange}
            placeholder="Brief title of your complaint"
            required
          />
        </div>

        <div className="form-group">
          <label>Description *</label>
          <textarea
            name="description"
            value={formData.description}
            onChange={handleChange}
            placeholder="Please provide detailed description of the issue..."
            rows="5"
            required
          />
        </div>

        <div className="form-row">
          <div className="form-group">
            <label>Department</label>
            <select
              name="department"
              value={formData.department}
              onChange={handleChange}
            >
              {departments.map(dept => (
                <option key={dept} value={dept}>{dept}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label>Location</label>
            <div className="location-input">
              <input
                type="text"
                name="location"
                value={formData.location}
                onChange={handleChange}
                placeholder="Enter location or use GPS"
              />
              <button 
                type="button" 
                onClick={getLocation}
                className="location-btn"
              >
                <FaMapMarkerAlt /> Get Location
              </button>
            </div>
          </div>
        </div>

        <div className="form-group">
          <label>Attachment (Image/Document)</label>
          <div className="file-input">
            <input
              type="file"
              id="file"
              onChange={handleFileChange}
              accept="image/*,.pdf,.doc,.docx"
            />
            <label htmlFor="file" className="file-label">
              <FaUpload /> Choose File
            </label>
            {file && <span className="file-name">{file.name}</span>}
          </div>
          <small>Max size: 5MB. Supported: Images, PDF, DOC</small>
        </div>

        <button 
          type="submit" 
          className="btn-primary"
          disabled={loading}
        >
          {loading ? 'Submitting...' : 'Submit Complaint'}
        </button>
      </form>

      <div className="ai-note">
        <p>🤖 Our AI system will automatically categorize and prioritize your complaint for faster resolution.</p>
      </div>
    </div>
  );
};

export default CitizenForm;