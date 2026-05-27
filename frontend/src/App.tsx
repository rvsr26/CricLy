import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { RootState } from './store/store';
import Layout from './components/Layout';
import Home from './pages/Home';
import LiveMatch from './pages/LiveMatch';
import ScoringPanel from './pages/ScoringPanel';
import Login from './pages/Login';
import LandingPage from './pages/LandingPage';
import DeveloperPortal from './pages/DeveloperPortal';
import CommandPalette from './components/CommandPalette';
import FantasyAI from './components/FantasyAI';

const ProtectedRoute = ({ children, role }: { children: React.ReactNode, role?: string }) => {
  const { isAuthenticated, user } = useSelector((state: RootState) => state.auth);
  if (!isAuthenticated) return <Navigate to="/login" />;
  if (role && user?.role !== role && user?.role !== 'admin') return <Navigate to="/" />;
  return <>{children}</>;
};

function App() {
  return (
    <Router>
      <CommandPalette />
      <Layout>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/scores" element={<Home />} />
          <Route path="/match/:id" element={<LiveMatch />} />
          <Route path="/login" element={<Login />} />
          <Route path="/analytics" element={<DeveloperPortal />} />
          <Route path="/ai-insights" element={<FantasyAI />} />
          
          <Route 
            path="/admin/:id" 
            element={
              <ProtectedRoute role="analyst">
                <ScoringPanel />
              </ProtectedRoute>
            } 
          />
          
          <Route 
            path="/admin" 
            element={
              <ProtectedRoute role="admin">
                <div className="glass-panel p-10 text-center space-y-4">
                   <h1 className="text-3xl font-black">Admin Console</h1>
                   <p className="text-slate-400">Select a match from the Home page to start scoring.</p>
                </div>
              </ProtectedRoute>
            } 
          />

          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </Layout>
    </Router>
  );
}

export default App;

// clean up imports in App.tsx (2026-05-27 17:50:43 +0530)
