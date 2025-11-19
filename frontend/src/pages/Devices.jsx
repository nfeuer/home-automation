import React, { useState, useEffect } from 'react'
import { Power, PowerOff, Plus, Trash2, Edit } from 'lucide-react'
import { getDevices, deleteDevice, sendDeviceCommand } from '../services/api'

function Devices() {
  const [devices, setDevices] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState({ type: '', room: '' })

  useEffect(() => {
    loadDevices()
  }, [])

  const loadDevices = async () => {
    try {
      const response = await getDevices(filter)
      setDevices(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading devices:', error)
      setLoading(false)
    }
  }

  const handleDeleteDevice = async (deviceId) => {
    if (window.confirm('Are you sure you want to delete this device?')) {
      try {
        await deleteDevice(deviceId)
        loadDevices()
      } catch (error) {
        console.error('Error deleting device:', error)
      }
    }
  }

  const handleToggleDevice = async (device) => {
    try {
      const command = device.state.power === 'on' ? 'turn_off' : 'turn_on'
      await sendDeviceCommand(device.device_id, command, {})
      loadDevices()
    } catch (error) {
      console.error('Error toggling device:', error)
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
      <div className="page-header flex-between">
        <div>
          <h2>Devices</h2>
          <p>Manage your connected devices</p>
        </div>
        <button className="primary">
          <Plus size={16} style={{ marginRight: '8px' }} />
          Add Device
        </button>
      </div>

      {/* Filters */}
      <div className="card mb-20">
        <div className="flex gap-20">
          <div className="form-group" style={{ marginBottom: 0, flex: 1 }}>
            <label>Filter by Type</label>
            <select
              value={filter.type}
              onChange={(e) => setFilter({ ...filter, type: e.target.value })}
            >
              <option value="">All Types</option>
              <option value="light">Light</option>
              <option value="switch">Switch</option>
              <option value="sensor">Sensor</option>
              <option value="thermostat">Thermostat</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0, flex: 1 }}>
            <label>Filter by Room</label>
            <select
              value={filter.room}
              onChange={(e) => setFilter({ ...filter, room: e.target.value })}
            >
              <option value="">All Rooms</option>
              <option value="living_room">Living Room</option>
              <option value="bedroom">Bedroom</option>
              <option value="kitchen">Kitchen</option>
              <option value="bathroom">Bathroom</option>
            </select>
          </div>
          <button className="primary" onClick={loadDevices} style={{ alignSelf: 'flex-end' }}>
            Apply Filters
          </button>
        </div>
      </div>

      {/* Devices Grid */}
      <div className="grid grid-3">
        {devices.map((device) => (
          <div key={device.id} className="card">
            <div className="flex-between mb-10">
              <div>
                <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '4px' }}>
                  {device.name}
                </h3>
                <div style={{ fontSize: '14px', color: '#666' }}>
                  {device.device_type} • {device.room || 'No room'}
                </div>
              </div>
              {device.online ? (
                <Power size={24} color="#28a745" />
              ) : (
                <PowerOff size={24} color="#dc3545" />
              )}
            </div>

            <div className="flex gap-10 mb-15">
              <span className={`badge ${device.online ? 'online' : 'offline'}`}>
                {device.online ? 'Online' : 'Offline'}
              </span>
              <span className="badge">{device.protocol}</span>
              {device.enabled && <span className="badge enabled">Enabled</span>}
            </div>

            {/* Device State */}
            {device.state && Object.keys(device.state).length > 0 && (
              <div
                style={{
                  padding: '10px',
                  background: '#f8f9fa',
                  borderRadius: '6px',
                  marginBottom: '15px',
                  fontSize: '13px',
                }}
              >
                {Object.entries(device.state).map(([key, value]) => (
                  <div key={key} style={{ marginBottom: '4px' }}>
                    <strong>{key}:</strong> {String(value)}
                  </div>
                ))}
              </div>
            )}

            {/* Actions */}
            <div className="flex gap-10">
              {device.capabilities.includes('power') && (
                <button
                  className={device.state.power === 'on' ? 'danger' : 'success'}
                  onClick={() => handleToggleDevice(device)}
                  style={{ flex: 1 }}
                >
                  {device.state.power === 'on' ? 'Turn Off' : 'Turn On'}
                </button>
              )}
              <button className="secondary" title="Edit">
                <Edit size={16} />
              </button>
              <button
                className="danger"
                onClick={() => handleDeleteDevice(device.device_id)}
                title="Delete"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {devices.length === 0 && (
        <div className="card text-center" style={{ padding: '60px' }}>
          <Lightbulb size={48} color="#ccc" style={{ margin: '0 auto 16px' }} />
          <h3>No devices found</h3>
          <p style={{ color: '#666' }}>Add devices to get started</p>
        </div>
      )}
    </div>
  )
}

export default Devices
