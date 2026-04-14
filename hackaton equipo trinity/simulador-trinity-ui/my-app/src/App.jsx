import { BrowserRouter, Routes, Route } from "react-router-dom";
import Login from "./Login";
import SimulatorForm from "./SimulatorForm";
import Dashboard from "./Dashboard";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Login />} />
        <Route path="/simulator" element={<SimulatorForm />} />
        <Route path="/dashboard" element={<Dashboard />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
