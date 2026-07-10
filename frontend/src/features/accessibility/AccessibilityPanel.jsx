import { useState, useEffect } from 'react'

const API = '/api'

export default function AccessibilityPanel() {
  const [locations, setLocations] = useState({})
  const [origin, setOrigin] = useState('G-A')
  const [destination, setDestination] = useState('Z-B1')
  const [wheelchair, setWheelchair] = useState(true)
  const [route, setRoute] = useState(null)
  const [captions, setCaptions] = useState([])
  const [loading, setLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('routing')

  useEffect(() => {
    fetch(`${API}/accessibility/locations`)
      .then(r => r.json()).then(setLocations).catch(console.error)
    fetch(`${API}/accessibility/captioning`)
      .then(r => r.json()).then(data => setCaptions(data.captions || [])).catch(console.error)
  }, [])

  const allLocations = Object.values(locations).flat()

  const findRoute = async () => {
    setLoading(true)
    try {
      const res = await fetch(`${API}/accessibility/route`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ origin, destination, wheelchair }),
      })
      setRoute(await res.json())
    } catch (e) { console.error(e) }
    finally { setLoading(false) }
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      <div className="tabs">
        <button className={`tab ${activeTab === 'routing' ? 'active' : ''}`} onClick={() => setActiveTab('routing')}>
          ♿ Accessible Routing
        </button>
        <button className={`tab ${activeTab === 'captioning' ? 'active' : ''}`} onClick={() => setActiveTab('captioning')}>
          👁️ Live Captioning
        </button>
      </div>

      {activeTab === 'routing' && (
        <>
          {/* Route Finder */}
          <div className="card animate-in">
            <div className="card-header">
              <span className="card-title">♿ Accessible Route Finder</span>
            </div>
            <p style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginBottom: '16px' }}>
              Finds step-free, wheelchair-friendly routes using Dijkstra's algorithm on the stadium accessibility graph.
            </p>

            <div className="grid-2" style={{ marginBottom: '16px' }}>
              <div>
                <label style={{ fontSize: '11px', color: 'var(--color-text-muted)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Origin</label>
                <select className="input select" value={origin} onChange={e => setOrigin(e.target.value)} id="route-origin">
                  {allLocations.map(l => <option key={l.id} value={l.id}>{l.id} — {l.name}</option>)}
                </select>
              </div>
              <div>
                <label style={{ fontSize: '11px', color: 'var(--color-text-muted)', fontWeight: 600, display: 'block', marginBottom: '6px' }}>Destination</label>
                <select className="input select" value={destination} onChange={e => setDestination(e.target.value)} id="route-destination">
                  {allLocations.map(l => <option key={l.id} value={l.id}>{l.id} — {l.name}</option>)}
                </select>
              </div>
            </div>

            <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '16px', flexWrap: 'wrap' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer' }}>
                <input type="checkbox" checked={wheelchair} onChange={e => setWheelchair(e.target.checked)}
                  style={{ accentColor: 'var(--color-fifa-blue)' }} />
                <span style={{ fontSize: '12px', fontWeight: 600, color: 'var(--color-text-secondary)' }}>
                  ♿ Wheelchair / Step-free only
                </span>
              </label>
              <button className="btn btn-primary" onClick={findRoute} disabled={loading}>
                {loading ? 'Finding route...' : '🗺️ Find Route'}
              </button>
            </div>
          </div>

          {/* Route Result */}
          {route && !route.error && (
            <div className="card animate-in" style={{ borderColor: 'rgba(20, 184, 166, 0.2)' }}>
              <div className="card-header">
                <span className="card-title">🗺️ Route Found</span>
                <span className={`badge ${wheelchair ? 'badge-normal' : 'badge-elevated'}`}>
                  {wheelchair ? '♿ Accessible' : 'Standard'}
                </span>
              </div>

              {/* Route Stats */}
              <div className="grid-3" style={{ marginBottom: '16px' }}>
                <div className="stat-card">
                  <span className="stat-label">Distance</span>
                  <span className="stat-value" style={{ fontSize: '20px' }}>{route.total_distance_meters}m</span>
                </div>
                <div className="stat-card">
                  <span className="stat-label">Walk Time</span>
                  <span className="stat-value" style={{ fontSize: '20px' }}>{route.estimated_walk_time_min} min</span>
                </div>
                <div className="stat-card">
                  <span className="stat-label">Stops</span>
                  <span className="stat-value" style={{ fontSize: '20px' }}>{route.path?.length || 0}</span>
                </div>
              </div>

              {/* Visual Path */}
              <div style={{ position: 'relative', padding: '16px', background: 'rgba(20,184,166,0.04)', borderRadius: '10px', border: '1px solid rgba(20,184,166,0.1)', marginBottom: '16px' }}>
                <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-fifa-teal)', marginBottom: '12px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
                  Route Path
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: '4px' }}>
                  {(route.path || []).map((p, i) => (
                    <span key={i} style={{ display: 'flex', alignItems: 'center', gap: '4px' }}>
                      <span style={{
                        padding: '4px 10px',
                        background: i === 0 ? 'rgba(59,130,246,0.15)' : i === route.path.length - 1 ? 'rgba(16,185,129,0.15)' : 'rgba(255,255,255,0.04)',
                        borderRadius: '6px',
                        fontSize: '11px',
                        fontWeight: 600,
                        color: i === 0 ? 'var(--color-fifa-blue-light)' : i === route.path.length - 1 ? 'var(--color-success)' : 'var(--color-text-secondary)',
                        border: `1px solid ${i === 0 ? 'rgba(59,130,246,0.2)' : i === route.path.length - 1 ? 'rgba(16,185,129,0.2)' : 'var(--color-border)'}`,
                      }}>
                        {p.id}
                      </span>
                      {i < route.path.length - 1 && <span style={{ color: 'var(--color-text-muted)', fontSize: '12px' }}>→</span>}
                    </span>
                  ))}
                </div>
              </div>

              {/* Turn-by-Turn Directions */}
              <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-text-muted)', marginBottom: '8px', textTransform: 'uppercase' }}>
                Turn-by-Turn Directions
              </div>
              <div className="reasoning-steps">
                {(route.directions || []).map((dir, i) => (
                  <div key={i} className={`reasoning-step ${dir.accessible ? 'success' : 'warning'}`}>
                    <span className="step-number" style={{ fontSize: '14px' }}>{dir.icon}</span>
                    <div>
                      <div style={{ fontSize: '12px', fontWeight: 600, color: 'var(--color-text-primary)', marginBottom: '2px' }}>
                        {dir.instruction}
                      </div>
                      <div style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
                        Path: {dir.path_type} · Direction: {dir.compass}
                        {!dir.accessible && ' · ⚠️ Not wheelchair accessible'}
                      </div>
                    </div>
                  </div>
                ))}
              </div>

              {/* Accessibility Features */}
              {route.accessibility_features?.length > 0 && (
                <div style={{ marginTop: '12px' }}>
                  <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-text-muted)', marginBottom: '8px', textTransform: 'uppercase' }}>
                    ♿ Accessibility Features on Route
                  </div>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                    {route.accessibility_features.map((f, i) => (
                      <span key={i} style={{ fontSize: '10px', padding: '3px 10px', background: 'rgba(16,185,129,0.08)', border: '1px solid rgba(16,185,129,0.15)', borderRadius: '20px', color: 'var(--color-success)' }}>
                        ✓ {f}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          {route?.error && (
            <div className="card" style={{ borderColor: 'rgba(239,68,68,0.2)', background: 'rgba(239,68,68,0.04)' }}>
              <div style={{ fontSize: '13px', fontWeight: 700, color: '#ef4444', marginBottom: '6px' }}>❌ {route.error}</div>
              {route.suggestion && <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)' }}>{route.suggestion}</p>}
              {route.accessibility_note && <p style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginTop: '8px' }}>{route.accessibility_note}</p>}
            </div>
          )}
        </>
      )}

      {/* Captioning Tab */}
      {activeTab === 'captioning' && (
        <div className="card animate-in">
          <div className="card-header">
            <span className="card-title">👁️ Real-Time Captioning for Deaf/HoH Fans</span>
            <span className="badge badge-normal">Live</span>
          </div>
          <p style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginBottom: '16px' }}>
            Converts stadium audio announcements into visual text directives with priority indicators.
          </p>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {captions.map(cap => (
              <div key={cap.id} style={{
                padding: '12px 16px',
                background: cap.visual_alert ? 'rgba(239,68,68,0.06)' : 'rgba(255,255,255,0.02)',
                borderRadius: '10px',
                border: `1px solid ${cap.visual_alert ? 'rgba(239,68,68,0.15)' : 'var(--color-border)'}`,
                animation: cap.flash_screen ? 'pulse-badge 1.5s infinite' : 'none',
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '6px' }}>
                    {cap.icon} {cap.type.replace('_', ' ').toUpperCase()}
                  </span>
                  <span className={`badge badge-${cap.priority === 'critical' ? 'critical' : cap.priority === 'high' ? 'warning' : 'normal'}`}>
                    {cap.priority}
                  </span>
                </div>
                <p style={{ fontSize: '14px', fontWeight: 500, color: 'var(--color-text-primary)', lineHeight: 1.6 }}>
                  {cap.visual_text}
                </p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
