import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { getHistory } from '../services/api';

function History() {
  const [datasets, setDatasets] = useState([]);
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    loadHistory();
  }, []);

  const loadHistory = async () => {
    try {
      setLoading(true);
      const data = await getHistory();
      setDatasets(data);
    } catch (error) {
      console.error('Error loading history:', error);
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
        <h2>Upload History (Last 5 Datasets)</h2>
        {datasets.length === 0 ? (
          <p>No upload history available.</p>
        ) : (
          <ul className="history-list">
            {datasets.map((dataset) => (
              <li key={dataset.id} className="history-item">
                <div>
                  <strong>{dataset.name}</strong>
                  <br />
                  <small>{new Date(dataset.uploaded_at).toLocaleString()}</small>
                  <br />
                  <small>
                    {dataset.total_count} equipment | 
                    Avg Flow: {dataset.avg_flowrate.toFixed(2)} | 
                    Avg Pressure: {dataset.avg_pressure.toFixed(2)} | 
                    Avg Temp: {dataset.avg_temperature.toFixed(2)}
                  </small>
                </div>
                <button 
                  className="btn btn-primary"
                  onClick={() => navigate(`/dataset/${dataset.id}`)}
                >
                  View
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

export default History;
