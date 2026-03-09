import React, { useState, useEffect } from 'react';
import { Routes, Route, Link } from 'react-router-dom';
import { 
  FaTachometerAlt, 
  FaList, 
  FaChartBar,
  FaExclamationTriangle,
  FaCheckCircle,
  FaClock,
  FaUsers
} from 'react-icons/fa';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
} from 'chart.js';
import { Bar, Pie } from 'react-chartjs-2';
import { getDashboardStats, getAllComplaints, updateComplaint } from '../services/api';
import toast from 'react-hot-toast';

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Title,
  Tooltip,
  Legend,
  ArcElement
);

const AdminDashboard = () => {
  const [stats, setStats] = useState(null);
  const [complaints, setComplaints] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    status: '',
    priority: '',
    page: 1
  });

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      const statsResponse = await getDashboardStats();
      setStats(statsResponse.stats);
      
      const complaintsResponse = await getAllComplaints(1, filters);
      setComplaints(complaintsResponse.complaints);
    } catch (error) {
      toast.error('Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  const handleStatusUpdate = async (trackingId, newStatus) => {
    try {
      await updateComplaint(trackingId, { status: newStatus });
      toast.success('Status updated successfully');
      fetchDashboardData(); // Refresh data
    } catch (error) {
      toast.error('Failed to update status');
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="loader"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  // Chart configurations
  const priorityChartData = {
    labels: ['High', 'Medium', 'Low'],
    datasets: [{
      data: [
        stats?.priority?.high || 0,
        stats?.priority?.medium || 0,
        stats?.priority?.low || 0
      ],
      backgroundColor: ['#ff4444', '#ffbb33', '#00C851'],
      borderWidth: 1
    }]
  };

  const departmentChartData = {
    labels: stats?.departments?.map(d => d.name) || [],
    datasets: [{
      label: 'Complaints by Department',
      data: stats?.departments?.map(d => d.count) || [],
      backgroundColor: '#4e73df',
    }]
  };

  return (
    <div className="dashboard-container">
      <div className="sidebar">
        <h3>Admin Panel</h3>
        <ul>
          <li className="active">
            <FaTachometerAlt /> Dashboard
          </li>
          <li>
            <FaList /> All Complaints
          </li>
          <li>
            <FaUsers /> Citizens
          </li>
          <li>
            <FaChartBar /> Analytics
          </li>
        </ul>
      </div>

      <div className="main-content">
        <div className="stats-grid">
          <div className="stat-card">
            <div className="stat-icon blue">
              <FaList />
            </div>
            <div className="stat-info">
              <h3>{stats?.total || 0}</h3>
              <p>Total Complaints</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon yellow">
              <FaClock />
            </div>
            <div className="stat-info">
              <h3>{stats?.pending || 0}</h3>
              <p>Pending</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon orange">
              <FaExclamationTriangle />
            </div>
            <div className="stat-info">
              <h3>{stats?.priority?.high || 0}</h3>
              <p>High Priority</p>
            </div>
          </div>

          <div className="stat-card">
            <div className="stat-icon green">
              <FaCheckCircle />
            </div>
            <div className="stat-info">
              <h3>{stats?.resolved || 0}</h3>
              <p>Resolved</p>
            </div>
          </div>
        </div>

        <div className="charts-row">
          <div className="chart-card">
            <h3>Priority Distribution</h3>
            <Pie data={priorityChartData} />
          </div>
          
          <div className="chart-card">
            <h3>Department-wise Complaints</h3>
            <Bar 
              data={departmentChartData}
              options={{
                responsive: true,
                plugins: {
                  legend: { display: false }
                }
              }}
            />
          </div>
        </div>

        <div className="recent-complaints">
          <h3>Recent Complaints</h3>
          <div className="complaints-table">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Title</th>
                  <th>Department</th>
                  <th>Priority</th>
                  <th>Status</th>
                  <th>Date</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {complaints.map(complaint => (
                  <tr key={complaint.id}>
                    <td>{complaint.id}</td>
                    <td>{complaint.title}</td>
                    <td>{complaint.department}</td>
                    <td>
                      <span className={`priority-badge ${complaint.priority.toLowerCase()}`}>
                        {complaint.priority}
                      </span>
                    </td>
                    <td>
                      <select
                        value={complaint.status}
                        onChange={(e) => handleStatusUpdate(complaint.id, e.target.value)}
                        className="status-select"
                      >
                        <option value="Pending">Pending</option>
                        <option value="In Progress">In Progress</option>
                        <option value="Resolved">Resolved</option>
                      </select>
                    </td>
                    <td>{complaint.created_at}</td>
                    <td>
                      <button className="view-btn">View</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default AdminDashboard;