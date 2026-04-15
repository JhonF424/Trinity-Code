import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { useState } from "react";
import Login from "./Login";
import SimulatorForm from "./SimulatorForm";
import Dashboard from "./Dashboard";
import ComparativoSimulacion from "./ComparativoSimulacion";

function App() {
  const [authToken, setAuthToken] = useState(
    () => window.localStorage.getItem("trinityAuthToken") ?? ""
  );

  const handleLogin = (token) => {
    window.localStorage.setItem("trinityAuthToken", token);
    setAuthToken(token);
  };

  const handleLogout = () => {
    window.localStorage.removeItem("trinityAuthToken");
    setAuthToken("");
  };

  return (
    <BrowserRouter>
      <Routes>
        <Route
          path="/"
          element={
            authToken
              ? <Navigate to="/simulator" replace />
              : <Login onLogin={handleLogin} />
          }
        />
        <Route
          path="/simulator"
          element={
            authToken
              ? <SimulatorForm authToken={authToken} onLogout={handleLogout} />
              : <Navigate to="/" replace />
          }
        />
        <Route
          path="/dashboard"
          element={
            authToken
              ? <Dashboard onLogout={handleLogout} authToken={authToken} />
              : <Navigate to="/" replace />
          }
        />
        <Route
          path="/compare"
          element={
            authToken
              ? <ComparativoSimulacion authToken={authToken} />
              : <Navigate to="/" replace />
          }
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
