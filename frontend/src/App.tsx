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
