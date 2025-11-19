import React from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import { Home, Lightbulb, Zap, Palette, Activity } from 'lucide-react'
import Dashboard from './pages/Dashboard'
import Devices from './pages/Devices'
import Automations from './pages/Automations'
import Scenes from './pages/Scenes'
import Events from './pages/Events'
import './App.css'

function App() {
  return (
    <Router>
      <div className="app">
        <nav className="sidebar">
          <div className="sidebar-header">
            <h1>Home Hub</h1>
          </div>
          <ul className="nav-menu">
            <li>
              <Link to="/" className="nav-link">
                <Home size={20} />
                <span>Dashboard</span>
              </Link>
            </li>
            <li>
              <Link to="/devices" className="nav-link">
                <Lightbulb size={20} />
                <span>Devices</span>
              </Link>
            </li>
            <li>
              <Link to="/automations" className="nav-link">
                <Zap size={20} />
                <span>Automations</span>
              </Link>
            </li>
            <li>
              <Link to="/scenes" className="nav-link">
                <Palette size={20} />
                <span>Scenes</span>
              </Link>
            </li>
            <li>
              <Link to="/events" className="nav-link">
                <Activity size={20} />
                <span>Events</span>
              </Link>
            </li>
          </ul>
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/devices" element={<Devices />} />
            <Route path="/automations" element={<Automations />} />
            <Route path="/scenes" element={<Scenes />} />
            <Route path="/events" element={<Events />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
