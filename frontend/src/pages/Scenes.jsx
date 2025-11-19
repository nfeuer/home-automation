import React, { useState, useEffect } from 'react'
import { Plus, Trash2, Edit, Play, Star } from 'lucide-react'
import { getScenes, deleteScene, activateScene, updateScene } from '../services/api'

function Scenes() {
  const [scenes, setScenes] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadScenes()
  }, [])

  const loadScenes = async () => {
    try {
      const response = await getScenes()
      setScenes(response.data)
      setLoading(false)
    } catch (error) {
      console.error('Error loading scenes:', error)
      setLoading(false)
    }
  }

  const handleDeleteScene = async (id) => {
    if (window.confirm('Are you sure you want to delete this scene?')) {
      try {
        await deleteScene(id)
        loadScenes()
      } catch (error) {
        console.error('Error deleting scene:', error)
      }
    }
  }

  const handleActivateScene = async (id) => {
    try {
      await activateScene(id)
      alert('Scene activated successfully')
    } catch (error) {
      console.error('Error activating scene:', error)
      alert('Failed to activate scene')
    }
  }

  const handleToggleFavorite = async (scene) => {
    try {
      await updateScene(scene.id, { favorite: !scene.favorite })
      loadScenes()
    } catch (error) {
      console.error('Error toggling favorite:', error)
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
          <h2>Scenes</h2>
          <p>Manage and activate scenes</p>
        </div>
        <button className="primary">
          <Plus size={16} style={{ marginRight: '8px' }} />
          Create Scene
        </button>
      </div>

      {/* Scenes Grid */}
      <div className="grid grid-3">
        {scenes.map((scene) => (
          <div key={scene.id} className="card">
            <div className="flex-between mb-15">
              <div style={{ flex: 1 }}>
                <h3 style={{ fontSize: '18px', fontWeight: '600', marginBottom: '8px' }}>
                  {scene.name}
                  {scene.favorite && (
                    <Star
                      size={16}
                      fill="#ffc107"
                      color="#ffc107"
                      style={{ marginLeft: '8px' }}
                    />
                  )}
                </h3>
                {scene.description && (
                  <p style={{ fontSize: '14px', color: '#666', marginBottom: '10px' }}>
                    {scene.description}
                  </p>
                )}
              </div>
              {scene.icon && <div style={{ fontSize: '32px' }}>{scene.icon}</div>}
            </div>

            {/* Device States */}
            <div style={{ marginBottom: '15px' }}>
              <div style={{ fontSize: '13px', fontWeight: '600', marginBottom: '8px', color: '#555' }}>
                Devices ({scene.device_states.length})
              </div>
              <div style={{ padding: '10px', background: '#f8f9fa', borderRadius: '6px', maxHeight: '120px', overflowY: 'auto' }}>
                {scene.device_states.map((ds, idx) => (
                  <div key={idx} style={{ fontSize: '13px', marginBottom: '4px' }}>
                    • {ds.device_id}
                  </div>
                ))}
              </div>
            </div>

            {/* Tags */}
            {scene.tags && scene.tags.length > 0 && (
              <div className="flex gap-10 mb-15" style={{ flexWrap: 'wrap' }}>
                {scene.tags.map((tag, idx) => (
                  <span key={idx} className="badge">{tag}</span>
                ))}
              </div>
            )}

            {/* Action Buttons */}
            <div className="flex gap-10">
              <button
                className="primary"
                onClick={() => handleActivateScene(scene.id)}
                style={{ flex: 1 }}
                disabled={!scene.enabled}
              >
                <Play size={16} style={{ marginRight: '8px' }} />
                Activate
              </button>
              <button
                className="secondary"
                onClick={() => handleToggleFavorite(scene)}
                title="Toggle favorite"
              >
                <Star size={16} fill={scene.favorite ? '#ffc107' : 'none'} />
              </button>
              <button className="secondary" title="Edit">
                <Edit size={16} />
              </button>
              <button
                className="danger"
                onClick={() => handleDeleteScene(scene.id)}
                title="Delete"
              >
                <Trash2 size={16} />
              </button>
            </div>
          </div>
        ))}
      </div>

      {scenes.length === 0 && (
        <div className="card text-center" style={{ padding: '60px' }}>
          <Palette size={48} color="#ccc" style={{ margin: '0 auto 16px' }} />
          <h3>No scenes found</h3>
          <p style={{ color: '#666' }}>Create your first scene to get started</p>
        </div>
      )}
    </div>
  )
}

export default Scenes
