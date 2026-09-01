import React, { lazy, Suspense } from "react";
import { BrowserRouter as Router, Routes, Route, Navigate } from "react-router-dom";
import { useSelector } from "react-redux";
import type { RootState } from "./store/store";
import Layout from "./components/Layout";
import CommandPalette from "./components/CommandPalette";

const Home = lazy(() => import("./pages/Home"));
const LiveMatch = lazy(() => import("./pages/LiveMatch"));
const ScoringPanel = lazy(() => import("./pages/ScoringPanel"));
const Login = lazy(() => import("./pages/Login"));
const LandingPage = lazy(() => import("./pages/LandingPage"));
const DeveloperPortal = lazy(() => import("./pages/DeveloperPortal"));
const AdminDashboard = lazy(() => import("./pages/AdminDashboard"));
const MatchScorecard = lazy(() => import("./pages/MatchScorecard"));
const PlayerProfile = lazy(() => import("./pages/PlayerProfile"));
const SeriesPage = lazy(() => import("./pages/SeriesPage"));

const ProtectedRoute = ({ children, allowedRoles }: { children: React.ReactNode; allowedRoles?: string[] }) => {
  const { isAuthenticated, user } = useSelector((state: RootState) => state.auth);
  if (!isAuthenticated) return <Navigate to="/login" />;
  if (allowedRoles && !allowedRoles.includes(user?.role || "") && user?.role !== "admin") {
    return <Navigate to="/scores" />;
  }
  return <>{children}</>;
};

const Spinner = () => (
  <div className="h-screen flex items-center justify-center text-primary font-black text-xl animate-pulse tracking-tighter">
    LOADING...
  </div>
);

function App() {
  return (
    <Router future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <CommandPalette />
      <Layout>
        <Suspense fallback={<Spinner />}>
          <Routes>
            <Route path="/" element={<LandingPage />} />
            <Route path="/scores" element={<Home />} />
            <Route path="/match/:id" element={<LiveMatch />} />
            <Route path="/scorecard/:id" element={<MatchScorecard />} />
            <Route path="/player/:id" element={<PlayerProfile />} />
            <Route path="/series" element={<SeriesPage />} />
            <Route path="/login" element={<Login />} />
            <Route path="/analytics" element={<DeveloperPortal />} />
            <Route path="/ai-insights" element={<DeveloperPortal />} />

            <Route
              path="/admin/:id"
              element={
                <ProtectedRoute allowedRoles={["scorer", "admin"]}>
                  <ScoringPanel />
                </ProtectedRoute>
              }
            />
            <Route
              path="/admin"
              element={
                <ProtectedRoute allowedRoles={["scorer", "admin"]}>
                  <AdminDashboard />
                </ProtectedRoute>
              }
            />

            <Route path="*" element={<Navigate to="/" />} />
          </Routes>
        </Suspense>
      </Layout>
    </Router>
  );
}

export default App;