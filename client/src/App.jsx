import { lazy, Suspense } from "react";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";

import { AuthProvider, useAuth } from "./context/AuthContext";

import Home from "./pages/Home";

import AddRide from "./pages/AddRide";
import Chat from "./pages/Chat";
import Profile from "./pages/Profile";
import RideAnalysis from "./pages/RideAnalysis";
import RideHistory from "./pages/RideHistory";
import Login from "./pages/Login";
import Signup from "./pages/Signup";
import Simulator from "./pages/Simulator";
import ShiftPlanner from "./pages/ShiftPlanner";
import { Anomalies, Prediction } from "./pages/Intelligence";

const Dashboard = lazy(() => import("./pages/Dashboard"));
const AlgorithmLab = lazy(() => import("./pages/AlgorithmLab"));

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth();
  if (loading) return <main className="account-page glass" role="status">Loading workspace…</main>;
  return user ? children : <Navigate to="/login" replace />;
}

function AppRoutes() {
  return (
    <Routes>
      <Route path="/" element={<Home />} />
      <Route path="/login" element={<Login />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/dashboard" element={<ProtectedRoute><Dashboard /></ProtectedRoute>} />
      <Route path="/add-ride" element={<ProtectedRoute><AddRide /></ProtectedRoute>} />
      <Route path="/analysis" element={<ProtectedRoute><RideAnalysis /></ProtectedRoute>} />
      <Route path="/ride-analysis/:id" element={<ProtectedRoute><RideAnalysis /></ProtectedRoute>} />
      <Route path="/history" element={<ProtectedRoute><RideHistory /></ProtectedRoute>} />
      <Route path="/anomalies" element={<ProtectedRoute><Anomalies /></ProtectedRoute>} />
      <Route path="/prediction" element={<ProtectedRoute><Prediction /></ProtectedRoute>} />
      <Route path="/simulator" element={<ProtectedRoute><Simulator /></ProtectedRoute>} />
      <Route path="/shift-planner" element={<ProtectedRoute><ShiftPlanner /></ProtectedRoute>} />
      <Route path="/algorithm-lab" element={<ProtectedRoute><AlgorithmLab /></ProtectedRoute>} />
      <Route path="/chat" element={<ProtectedRoute><Chat /></ProtectedRoute>} />
      <Route path="/profile" element={<ProtectedRoute><Profile /></ProtectedRoute>} />
    </Routes>
  );
}

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
        <Suspense fallback={<main className="account-page glass" role="status">Loading workspace…</main>}>
          <AppRoutes />
        </Suspense>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
