import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { uploadDataset } from '../services/api';

function Upload() {
  const [selectedFile, setSelectedFile] = useState(null);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(null);
  const navigate = useNavigate();

  const handleFileSelect = (e) => {
    setSelectedFile(e.target.files[0]);
    setError(null);
    setSuccess(null);
  };

  const handleUpload = async () => {
    if (!selectedFile) {
      setError('Please select a file');
      return;
    }

    if (!selectedFile.name.endsWith('.csv')) {
      setError('Only CSV files are allowed');
      return;
    }

    try {
      setUploading(true);
      setError(null);
      const dataset = await uploadDataset(selectedFile);
      setSuccess(`Successfully uploaded ${selectedFile.name}!`);
      setSelectedFile(null);
      
      // Navigate to dataset view after 2 seconds
      setTimeout(() => {
        navigate(`/dataset/${dataset.id}`);
      }, 2000);
    } catch (err) {
      setError(err.response?.data?.error || 'Upload failed. Please try again.');
    } finally {
      setUploading(false);
    }
  };

  return (
    <div className="container">
      <div className="card">
        <h2>Upload CSV Dataset</h2>
        
        {error && <div className="error-message">{error}</div>}
        {success && <div className="success-message">{success}</div>}

        <div className="upload-section">
          <input
            type="file"
            accept=".csv"
            onChange={handleFileSelect}
            className="file-input"
            id="file-input"
          />
          <label htmlFor="file-input" style={{ cursor: 'pointer', marginBottom: '1rem', display: 'inline-block' }}>
            <div style={{ 
              padding: '2rem', 
              border: '2px dashed #667eea', 
              borderRadius: '10px',
              textAlign: 'center'
            }}>
              <p style={{ fontSize: '1.2rem', margin: '0 0 0.5rem 0' }}>
                📁 {selectedFile ? selectedFile.name : 'Click to select CSV file'}
              </p>
              <p style={{ color: '#666', margin: 0 }}>
                CSV file with columns: Equipment Name, Type, Flowrate, Pressure, Temperature
              </p>
            </div>
          </label>
          
          <button
            onClick={handleUpload}
            disabled={!selectedFile || uploading}
            className="upload-button"
            style={{ marginTop: '1rem', width: '100%' }}
          >
            {uploading ? 'Uploading...' : 'Upload Dataset'}
          </button>
        </div>

        <div style={{ marginTop: '2rem', padding: '1rem', backgroundColor: '#f9f9ff', borderRadius: '5px' }}>
          <h3>CSV Format Requirements:</h3>
          <ul style={{ textAlign: 'left' }}>
            <li>First row must contain headers: Equipment Name, Type, Flowrate, Pressure, Temperature</li>
            <li>All numeric values must be valid numbers</li>
            <li>File size should not exceed 5MB</li>
            <li>Only the last 5 datasets are stored</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default Upload;
