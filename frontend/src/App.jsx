import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AuthProvider } from "./context/AuthContext";
import ProtectedRoute from "./components/common/ProtectedRoute";
import AppLayout from "./components/layout/AppLayout";
import LandingPage from "./pages/LandingPage";
import LoginPage from "./pages/LoginPage";
import RegisterPage from "./pages/RegisterPage";
import DashboardPage from "./pages/DashboardPage";
import DatasetsPage from "./pages/DatasetsPage";
import DatasetWorkspacePage from "./pages/DatasetWorkspacePage";
import SettingsPage from "./pages/SettingsPage";

export default function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Routes>
          <Route path="/" element={<LandingPage />} />
          <Route path="/login" element={<LoginPage />} />
          <Route path="/register" element={<RegisterPage />} />

          <Route
            path="/dashboard"
            element={<ProtectedRoute><AppLayout><DashboardPage /></AppLayout></ProtectedRoute>}
          />
          <Route
            path="/datasets"
            element={<ProtectedRoute><AppLayout><DatasetsPage /></AppLayout></ProtectedRoute>}
          />
          <Route
            path="/datasets/:id"
            element={<ProtectedRoute><AppLayout><DatasetWorkspacePage /></AppLayout></ProtectedRoute>}
          />
          <Route
            path="/settings"
            element={<ProtectedRoute><AppLayout><SettingsPage /></AppLayout></ProtectedRoute>}
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </BrowserRouter>
    </AuthProvider>
  );
}