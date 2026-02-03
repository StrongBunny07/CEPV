import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getDatasets } from '../services/api';

function Dashboard() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadDatasets();
  }, []);

  const loadDatasets = async () => {
    try {
      setLoading(true);
      const data = await getDatasets();
      setDatasets(data);
    } catch (error) {
      console.error('Error loading datasets:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="container"><div className="loading">Loading...</div></div>;
  }

  return (
    <div className="container">
      <div className="card">
        <h2>Dashboard</h2>
        {datasets.length === 0 ? (
          <p>No datasets uploaded yet. <a href="/upload">Upload your first dataset</a></p>
        ) : (
          <>
            <div className="stats-grid">
              <div className="stat-card">
                <h3>Total Datasets</h3>
                <p>{datasets.length}</p>
              </div>
              <div className="stat-card">
                <h3>Total Equipment</h3>
                <p>{datasets.reduce((sum, d) => sum + d.total_count, 0)}</p>
              </div>
            </div>

            <h3 style={{ marginTop: '2rem' }}>Recent Datasets</h3>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Name</th>
                    <th>Upload Date</th>
                    <th>Equipment Count</th>
                    <th>Avg Flowrate</th>
                    <th>Avg Pressure</th>
                    <th>Avg Temperature</th>
                    <th>Action</th>
                  </tr>
                </thead>
                <tbody>
                  {datasets.map((dataset) => (
                    <tr key={dataset.id}>
                      <td>{dataset.name}</td>
                      <td>{new Date(dataset.uploaded_at).toLocaleString()}</td>
                      <td>{dataset.total_count}</td>
                      <td>{dataset.avg_flowrate.toFixed(2)}</td>
                      <td>{dataset.avg_pressure.toFixed(2)}</td>
                      <td>{dataset.avg_temperature.toFixed(2)}</td>
                      <td>
                        <button 
                          className="btn btn-primary" 
                          onClick={() => navigate(`/dataset/${dataset.id}`)}
                          style={{ padding: '0.5rem 1rem' }}
                        >
                          View Details
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}

export default Dashboard;
