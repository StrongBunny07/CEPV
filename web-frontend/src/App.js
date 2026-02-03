import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, Navigate } from 'react-router-dom';
import './App.css';
import Dashboard from './components/Dashboard';
import Upload from './components/Upload';
import DatasetView from './components/DatasetView';
import History from './components/History';
import Login from './components/Login';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [user, setUser] = useState(null);

  useEffect(() => {
    const token = localStorage.getItem('token');
    const userData = localStorage.getItem('user');
    if (token && userData) {
      setIsAuthenticated(true);
      setUser(JSON.parse(userData));
    }
  }, []);

  const handleLogout = () => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setIsAuthenticated(false);
    setUser(null);
  };

  return (
    <Router>
      <div className="App">
        <nav className="navbar">
          <div className="navbar-content">
            <h1>⚗️ Chemical Equipment Visualizer</h1>
            <div className="nav-links">
              <Link to="/">Dashboard</Link>
              <Link to="/upload">Upload</Link>
              <Link to="/history">History</Link>
              {isAuthenticated ? (
                <>
                  <span>Welcome, {user?.username}</span>
                  <button onClick={handleLogout} className="auth-button">Logout</button>
                </>
              ) : (
                <Link to="/login">Login</Link>
              )}
            </div>
          </div>
        </nav>

        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/upload" element={<Upload />} />
          <Route path="/dataset/:id" element={<DatasetView />} />
          <Route path="/history" element={<History />} />
          <Route 
            path="/login" 
            element={
              isAuthenticated ? 
              <Navigate to="/" /> : 
              <Login setIsAuthenticated={setIsAuthenticated} setUser={setUser} />
            } 
          />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
