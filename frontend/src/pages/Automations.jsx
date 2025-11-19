import React, { useState, useEffect } from 'react'
import { Plus, Trash2, Edit, Play, Pause } from 'lucide-react'
import { getAutomations, deleteAutomation, triggerAutomation, updateAutomation } from '../services/api'

function Automations() {
  const [automations, setAutomations] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAutomations()
  }, [])

  const loadAutomations = async () => {
    try {
      const response = await getAutomations()
      setAutomations(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading automations:', error)
      setLoading(false)
    }
  }

  const handleDeleteAutomation = async (id) => {
    if (window.confirm('Are you sure you want to delete this automation?')) {
      try {
        await deleteAutomation(id)
        loadAutomations()
      } catch (error) {
        console.error('Error deleting automation:', error)
      }
    }
  }

  const handleTriggerAutomation = async (id) => {
    try {
      await triggerAutomation(id)
      alert('Automation triggered successfully')
    } catch (error) {
      console.error('Error triggering automation:', error)
      alert('Failed to trigger automation')
    }
  }

  const handleToggleAutomation = async (automation) => {
    try {
      await updateAutomation(automation.id, { enabled: !automation.enabled })
      loadAutomations()
    } catch (error) {
      console.error('Error toggling automation:', error)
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
          <h2>Automations</h2>
          <p>Manage automation rules and triggers</p>
        </div>
        <button className="primary">
          <Plus size={16} style={{ marginRight: '8px' }} />
          Create Automation
        </button>
      </div>

      {/* Automations List */}
      <div className="grid grid-2">
        {automations.map((automation) => (
          <div key={automation.id} className="card">
            <div className="flex-between mb-15">
              <div style={{ flex: 1 }}>
                <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '8px' }}>
                  {automation.name}
                </h3>
                {automation.description && (
                  <p style={{ fontSize: '14px', color: '#666', marginBottom: '10px' }}>
                    {automation.description}
                  </p>
                )}
                <span className={`badge ${automation.enabled ? 'enabled' : 'disabled'}`}>
                  {automation.enabled ? 'Enabled' : 'Disabled'}
                </span>
              </div>
              <button
                className={automation.enabled ? 'secondary' : 'success'}
                onClick={() => handleToggleAutomation(automation)}
                style={{ height: 'fit-content' }}
              >
                {automation.enabled ? <Pause size={16} /> : <Play size={16} />}
              </button>
            </div>

            {/* Triggers */}
            <div style={{ marginBottom: '15px' }}>
              <div style={{ fontSize: '13px', fontWeight: '600', marginBottom: '8px', color: '#555' }}>
                Triggers ({automation.triggers.length})
              </div>
              <div style={{ padding: '10px', background: '#f8f9fa', borderRadius: '6px' }}>
                {automation.triggers.map((trigger, idx) => (
                  <div key={idx} style={{ fontSize: '13px', marginBottom: '4px' }}>
                    • {trigger.type}: {JSON.stringify(trigger).substring(0, 50)}...
                  </div>
                ))}
              </div>
            </div>

            {/* Actions */}
            <div style={{ marginBottom: '15px' }}>
              <div style={{ fontSize: '13px', fontWeight: '600', marginBottom: '8px', color: '#555' }}>
                Actions ({automation.actions.length})
              </div>
              <div style={{ padding: '10px', background: '#f8f9fa', borderRadius: '6px' }}>
                {automation.actions.map((action, idx) => (
                  <div key={idx} style={{ fontSize: '13px', marginBottom: '4px' }}>
                    • {action.type}
                  </div>
                ))}
              </div>
            </div>

            {/* Action Buttons */}
            <div className="flex gap-10">
              <button className="primary" onClick={() => handleTriggerAutomation(automation.id)} style={{ flex: 1 }}>
                <Play size={16} style={{ marginRight: '8px' }} />
                Trigger
              </button>
              <button className="secondary" title="Edit">
                <Edit size={16} />
              </button>
              <button
                className="danger"
                onClick={() => handleDeleteAutomation(automation.id)}
                title="Delete"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {automations.length === 0 && (
        <div className="card text-center" style={{ padding: '60px' }}>
          <Zap size={48} color="#ccc" style={{ margin: '0 auto 16px' }} />
          <h3>No automations found</h3>
          <p style={{ color: '#666' }}>Create your first automation to get started</p>
        </div>
      )}
    </div>
  )
}

export default Automations
