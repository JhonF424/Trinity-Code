import { useState } from "react";
import Login from "./Login";
import SimulatorForm from "./SimulatorForm";

function App() {
  const [authToken, setAuthToken] = useState(() => window.localStorage.getItem("trinityAuthToken") ?? "");

  const handleLogin = (token) => {
    window.localStorage.setItem("trinityAuthToken", token);
    setAuthToken(token);
  };

  const handleLogout = () => {
    window.localStorage.removeItem("trinityAuthToken");
    setAuthToken("");
  };

  if (!authToken) {
    return <Login onLogin={handleLogin} />;
  }

  return <SimulatorForm authToken={authToken} onLogout={handleLogout} />;
}

export default App;
