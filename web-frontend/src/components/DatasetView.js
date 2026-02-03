import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Chart as ChartJS, CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Title, Tooltip, Legend } from 'chart.js';
import { Bar, Line, Pie } from 'react-chartjs-2';
import { getDataset, getDatasetChartData, downloadPDF } from '../services/api';

ChartJS.register(CategoryScale, LinearScale, BarElement, LineElement, PointElement, ArcElement, Title, Tooltip, Legend);

function DatasetView() {
  const { id } = useParams();
  const [dataset, setDataset] = useState(null);
  const [chartData, setChartData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDataset();
  }, [id]);

  const loadDataset = async () => {
    try {
      setLoading(true);
      const [datasetData, chartDataResponse] = await Promise.all([
        getDataset(id),
        getDatasetChartData(id)
      ]);
      setDataset(datasetData);
      setChartData(chartDataResponse);
    } catch (error) {
      console.error('Error loading dataset:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDownloadPDF = async () => {
    try {
      const blob = await downloadPDF(id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `${dataset.name}_report.pdf`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      window.URL.revokeObjectURL(url);
    } catch (error) {
      console.error('Error downloading PDF:', error);
      alert('Failed to download PDF');
    }
  };

  if (loading) {
    return <div className="container"><div className="loading">Loading...</div></div>;
  }

  if (!dataset || !chartData) {
    return <div className="container"><div className="error-message">Dataset not found</div></div>;
  }

  // Prepare chart data
  const flowrateBarData = {
    labels: chartData.equipment_names.slice(0, 10),
    datasets: [{
      label: 'Flowrate',
      data: chartData.flowrates.slice(0, 10),
      backgroundColor: 'rgba(102, 126, 234, 0.6)',
      borderColor: 'rgba(102, 126, 234, 1)',
      borderWidth: 1
    }]
  };

  const pressureTempLineData = {
    labels: chartData.equipment_names.slice(0, 10),
    datasets: [
      {
        label: 'Pressure',
        data: chartData.pressures.slice(0, 10),
        borderColor: 'rgba(255, 99, 132, 1)',
        backgroundColor: 'rgba(255, 99, 132, 0.2)',
        tension: 0.4
      },
      {
        label: 'Temperature',
        data: chartData.temperatures.slice(0, 10),
        borderColor: 'rgba(54, 162, 235, 1)',
        backgroundColor: 'rgba(54, 162, 235, 0.2)',
        tension: 0.4
      }
    ]
  };

  const typePieData = {
    labels: Object.keys(chartData.type_distribution),
    datasets: [{
      data: Object.values(chartData.type_distribution),
      backgroundColor: [
        'rgba(255, 99, 132, 0.6)',
        'rgba(54, 162, 235, 0.6)',
        'rgba(255, 206, 86, 0.6)',
        'rgba(75, 192, 192, 0.6)',
        'rgba(153, 102, 255, 0.6)',
        'rgba(255, 159, 64, 0.6)',
      ],
      borderColor: [
        'rgba(255, 99, 132, 1)',
        'rgba(54, 162, 235, 1)',
        'rgba(255, 206, 86, 1)',
        'rgba(75, 192, 192, 1)',
        'rgba(153, 102, 255, 1)',
        'rgba(255, 159, 64, 1)',
      ],
      borderWidth: 1
    }]
  };

  return (
    <div className="container">
      <div className="card">
        <h2>{dataset.name}</h2>
        <p>Uploaded: {new Date(dataset.uploaded_at).toLocaleString()}</p>
        
        <div className="button-group">
          <button onClick={handleDownloadPDF} className="btn btn-primary">
            📄 Download PDF Report
          </button>
        </div>

        <div className="stats-grid">
          <div className="stat-card">
            <h3>Total Equipment</h3>
            <p>{dataset.total_count}</p>
          </div>
          <div className="stat-card">
            <h3>Avg Flowrate</h3>
            <p>{dataset.avg_flowrate.toFixed(2)}</p>
          </div>
          <div className="stat-card">
            <h3>Avg Pressure</h3>
            <p>{dataset.avg_pressure.toFixed(2)}</p>
          </div>
          <div className="stat-card">
            <h3>Avg Temperature</h3>
            <p>{dataset.avg_temperature.toFixed(2)}</p>
          </div>
        </div>
      </div>

      <div className="card">
        <h2>Visualizations</h2>
        <div className="charts-grid">
          <div className="chart-container">
            <h3>Flowrate by Equipment</h3>
            <Bar 
              data={flowrateBarData} 
              options={{
                responsive: true,
                plugins: {
                  legend: { position: 'top' },
                  title: { display: false }
                }
              }}
            />
          </div>
          
          <div className="chart-container">
            <h3>Equipment Type Distribution</h3>
            <Pie 
              data={typePieData}
              options={{
                responsive: true,
                plugins: {
                  legend: { position: 'right' }
                }
              }}
            />
          </div>
        </div>

        <div className="chart-container" style={{ marginTop: '2rem' }}>
          <h3>Pressure & Temperature Trends</h3>
          <Line 
            data={pressureTempLineData}
            options={{
              responsive: true,
              plugins: {
                legend: { position: 'top' }
              },
              scales: {
                y: { beginAtZero: true }
              }
            }}
          />
        </div>
      </div>

      <div className="card">
        <h2>Equipment Details</h2>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Name</th>
                <th>Type</th>
                <th>Flowrate</th>
                <th>Pressure</th>
                <th>Temperature</th>
              </tr>
            </thead>
            <tbody>
              {dataset.equipment && dataset.equipment.map((eq) => (
                <tr key={eq.id}>
                  <td>{eq.name}</td>
                  <td>{eq.type}</td>
                  <td>{eq.flowrate.toFixed(2)}</td>
                  <td>{eq.pressure.toFixed(2)}</td>
                  <td>{eq.temperature.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default DatasetView;
