import React, { useState, useEffect } from 'react'
import { Lightbulb, Zap, Palette, Activity, Power, PowerOff } from 'lucide-react'
import { getDevices, getAutomations, getScenes, getHealth } from '../services/api'
import websocket from '../services/websocket'

function Dashboard() {
  const [stats, setStats] = useState({
    devicesTotal: 0,
    devicesOnline: 0,
    automationsActive: 0,
    scenesTotal: 0,
  })
  const [recentDevices, setRecentDevices] = useState([])
  const [health, setHealth] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadDashboardData()

    // Connect to WebSocket
    websocket.connect()
    websocket.subscribe('devices')

    websocket.on('device_update', (data) => {
      loadDashboardData()
    })

    return () => {
      websocket.unsubscribe('devices')
      websocket.disconnect()
    }
  }, [])

  const loadDashboardData = async () => {
    try {
      const [devicesRes, automationsRes, scenesRes, healthRes] = await Promise.all([
        getDevices(),
        getAutomations(),
        getScenes(),
        getHealth(),
      ])

      const devices = devicesRes.data
      const devicesOnline = devices.filter((d) => d.online).length

      setStats({
        devicesTotal: devices.length,
        devicesOnline: devicesOnline,
        automationsActive: automationsRes.data.filter((a) => a.enabled).length,
        scenesTotal: scenesRes.data.length,
      })

      setRecentDevices(devices.slice(0, 6))
      setHealth(healthRes.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading dashboard:', error)
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
      </div>
    )
  }

  return (
    <div>
      <div className="page-header">
        <h2>Dashboard</h2>
        <p>Overview of your home automation system</p>
      </div>

      {/* Stats Cards */}
      <div className="grid grid-4 mb-20">
        <div className="card">
          <div className="flex-between">
            <div>
              <div style={{ fontSize: '14px', color: '#666', marginBottom: '8px' }}>
                Devices
              </div>
              <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#333' }}>
                {stats.devicesTotal}
              </div>
              <div style={{ fontSize: '12px', color: '#28a745', marginTop: '4px' }}>
                {stats.devicesOnline} online
              </div>
            </div>
            <Lightbulb size={40} color="#0066cc" strokeWidth={1.5} />
          </div>
        </div>

        <div className="card">
          <div className="flex-between">
            <div>
              <div style={{ fontSize: '14px', color: '#666', marginBottom: '8px' }}>
                Automations
              </div>
              <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#333' }}>
                {stats.automationsActive}
              </div>
              <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
                Active rules
              </div>
            </div>
            <Zap size={40} color="#0066cc" strokeWidth={1.5} />
          </div>
        </div>

        <div className="card">
          <div className="flex-between">
            <div>
              <div style={{ fontSize: '14px', color: '#666', marginBottom: '8px' }}>
                Scenes
              </div>
              <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#333' }}>
                {stats.scenesTotal}
              </div>
              <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
                Configured
              </div>
            </div>
            <Palette size={40} color="#0066cc" strokeWidth={1.5} />
          </div>
        </div>

        <div className="card">
          <div className="flex-between">
            <div>
              <div style={{ fontSize: '14px', color: '#666', marginBottom: '8px' }}>
                System
              </div>
              <div style={{ fontSize: '28px', fontWeight: 'bold', color: '#28a745' }}>
                {health?.status || 'N/A'}
              </div>
              <div style={{ fontSize: '12px', color: '#666', marginTop: '4px' }}>
                MQTT: {health?.mqtt_connected ? 'Connected' : 'Disconnected'}
              </div>
            </div>
            <Activity size={40} color="#28a745" strokeWidth={1.5} />
          </div>
        </div>
      </div>

      {/* Recent Devices */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Recent Devices</h3>
        </div>
        <div className="grid grid-3">
          {recentDevices.map((device) => (
            <div key={device.id} className="card" style={{ marginBottom: 0 }}>
              <div className="flex-between mb-10">
                <div>
                  <h4 style={{ fontSize: '16px', fontWeight: '600', marginBottom: '4px' }}>
                    {device.name}
                  </h4>
                  <div style={{ fontSize: '12px', color: '#666' }}>
                    {device.device_type}
                  </div>
                </div>
                {device.online ? (
                  <Power size={20} color="#28a745" />
                ) : (
                  <PowerOff size={20} color="#dc3545" />
                )}
              </div>
              <div className="flex gap-10">
                <span className={`badge ${device.online ? 'online' : 'offline'}`}>
                  {device.online ? 'Online' : 'Offline'}
                </span>
                <span className="badge">{device.protocol}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default Dashboard
