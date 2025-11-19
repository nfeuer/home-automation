import React, { useState, useEffect } from 'react'
import { Activity, AlertCircle, Info, AlertTriangle, XCircle } from 'lucide-react'
import { getEvents } from '../services/api'

function Events() {
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState({ severity: '', event_type: '' })

  useEffect(() => {
    loadEvents()
  }, [])

  const loadEvents = async () => {
    try {
      const response = await getEvents({ ...filter, limit: 100 })
      setEvents(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading events:', error)
      setLoading(false)
    }
  }

  const getSeverityIcon = (severity) => {
    switch (severity) {
      case 'critical':
        return <XCircle size={20} color="#dc3545" />
      case 'error':
        return <AlertCircle size={20} color="#dc3545" />
      case 'warning':
        return <AlertTriangle size={20} color="#ffc107" />
      case 'info':
        return <Info size={20} color="#0066cc" />
      default:
        return <Activity size={20} color="#6c757d" />
    }
  }

  const getSeverityColor = (severity) => {
    switch (severity) {
      case 'critical':
      case 'error':
        return '#dc3545'
      case 'warning':
        return '#ffc107'
      case 'info':
        return '#0066cc'
      default:
        return '#6c757d'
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
        <h2>Events</h2>
        <p>System and device event logs</p>
      </div>

      {/* Filters */}
      <div className="card mb-20">
        <div className="flex gap-20">
          <div className="form-group" style={{ marginBottom: 0, flex: 1 }}>
            <label>Filter by Severity</label>
            <select
              value={filter.severity}
              onChange={(e) => setFilter({ ...filter, severity: e.target.value })}
            >
              <option value="">All Severities</option>
              <option value="critical">Critical</option>
              <option value="error">Error</option>
              <option value="warning">Warning</option>
              <option value="info">Info</option>
              <option value="debug">Debug</option>
            </select>
          </div>
          <div className="form-group" style={{ marginBottom: 0, flex: 1 }}>
            <label>Filter by Type</label>
            <select
              value={filter.event_type}
              onChange={(e) => setFilter({ ...filter, event_type: e.target.value })}
            >
              <option value="">All Types</option>
              <option value="device_registered">Device Registered</option>
              <option value="device_state_changed">Device State Changed</option>
              <option value="automation_executed">Automation Executed</option>
              <option value="scene_activated">Scene Activated</option>
            </select>
          </div>
          <button className="primary" onClick={loadEvents} style={{ alignSelf: 'flex-end' }}>
            Apply Filters
          </button>
        </div>
      </div>

      {/* Events List */}
      <div className="card">
        <div className="card-header">
          <h3 className="card-title">Event Log</h3>
        </div>

        {events.length > 0 ? (
          <div style={{ maxHeight: '600px', overflowY: 'auto' }}>
            {events.map((event) => (
              <div
                key={event.id}
                style={{
                  padding: '15px',
                  borderBottom: '1px solid #e0e0e0',
                  display: 'flex',
                  gap: '15px',
                }}
              >
                <div style={{ paddingTop: '2px' }}>
                  {getSeverityIcon(event.severity)}
                </div>
                <div style={{ flex: 1 }}>
                  <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
                    <div>
                      <span
                        style={{
                          fontSize: '14px',
                          fontWeight: '600',
                          color: getSeverityColor(event.severity),
                        }}
                      >
                        {event.event_type}
                      </span>
                      {event.device_id && (
                        <span style={{ fontSize: '13px', color: '#666', marginLeft: '10px' }}>
                          Device: {event.device_id}
                        </span>
                      )}
                    </div>
                    <span style={{ fontSize: '12px', color: '#999' }}>
                      {new Date(event.created_at).toLocaleString()}
                    </span>
                  </div>
                  {event.message && (
                    <p style={{ fontSize: '14px', color: '#333', marginBottom: '8px' }}>
                      {event.message}
                    </p>
                  )}
                  {event.data && Object.keys(event.data).length > 0 && (
                    <details style={{ fontSize: '13px', color: '#666' }}>
                      <summary style={{ cursor: 'pointer', marginBottom: '5px' }}>
                        Event Data
                      </summary>
                      <pre
                        style={{
                          background: '#f8f9fa',
                          padding: '10px',
                          borderRadius: '4px',
                          overflow: 'auto',
                          marginTop: '5px',
                        }}
                      >
                        {JSON.stringify(event.data, null, 2)}
                      </pre>
                    </details>
                  )}
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center" style={{ padding: '60px' }}>
            <Activity size={48} color="#ccc" style={{ margin: '0 auto 16px' }} />
            <h3>No events found</h3>
            <p style={{ color: '#666' }}>Events will appear here as they occur</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default Events
