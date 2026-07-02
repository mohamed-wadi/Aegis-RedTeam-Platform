import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import ProtectedRoute from './components/common/ProtectedRoute';
import Navbar from './components/common/Navbar';
import Sidebar from './components/common/Sidebar';

// Pages
import LoginPage from './pages/LoginPage';
import RegisterPage from './pages/RegisterPage';
import DashboardPage from './pages/DashboardPage';
import TargetsPage from './pages/TargetsPage';
import TargetDetailPage from './pages/TargetDetailPage';
import ExploitationPage from './pages/ExploitationPage';
import StealthPage from './pages/StealthPage';
import WazuhPage from './pages/WazuhPage';
import ReportsPage from './pages/ReportsPage';

const AppLayout = ({ children }) => {
  return (
    <div className="app-container">
      <Navbar />
      <Sidebar />
      <main className="main-content" style={{ marginTop: '60px' }}>
        {children}
      </main>
    </div>
  );
};

function App() {
  return (
    <Router>
      <Routes>
        {/* Routes Publiques */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        {/* Routes Protégées par JWT */}
        <Route path="/" element={
          <ProtectedRoute>
            <AppLayout>
              <DashboardPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/targets" element={
          <ProtectedRoute>
            <AppLayout>
              <TargetsPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/targets/:id" element={
          <ProtectedRoute>
            <AppLayout>
              <TargetDetailPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/exploitation" element={
          <ProtectedRoute>
            <AppLayout>
              <ExploitationPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/stealth" element={
          <ProtectedRoute>
            <AppLayout>
              <StealthPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/wazuh" element={
          <ProtectedRoute>
            <AppLayout>
              <WazuhPage />
            </AppLayout>
          </ProtectedRoute>
        } />
        <Route path="/reports" element={
          <ProtectedRoute>
            <AppLayout>
              <ReportsPage />
            </AppLayout>
          </ProtectedRoute>
        } />
      </Routes>
    </Router>
  );
}

export default App;
