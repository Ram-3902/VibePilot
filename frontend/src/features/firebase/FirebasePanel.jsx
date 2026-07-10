import { useState, useEffect, useRef } from 'react'

const API = '/api'

export default function FirebasePanel() {
  const [state, setState] = useState(null)
  const [events, setEvents] = useState([])
  const [loading, setLoading] = useState(true)
  const [sseConnected, setSseConnected] = useState(false)
  const [surgeZone, setSurgeZone] = useState('Z-A1')
  const [surgeAmount, setSurgeAmount] = useState(2000)
  const evtRef = useRef(null)

  // Fetch initial state
  useEffect(() => {
    const fetchState = async () => {
      try {
        const [stateRes, eventsRes] = await Promise.all([
          fetch(`${API}/firebase/state`),
          fetch(`${API}/firebase/events?limit=20`),
        ])
        setState(await stateRes.json())
        const evData = await eventsRes.json()
        setEvents(evData.events || [])
      } catch (e) { console.error(e) }
      finally { setLoading(false) }
    }
    fetchState()
  }, [])

  // SSE Connection
  useEffect(() => {
    try {
      const es = new EventSource(`${API}/firebase/stream`)
      evtRef.current = es

      es.addEventListener('init', (e) => {
        setSseConnected(true)
        const data = JSON.parse(e.data)
        setState(data)
      })

      es.addEventListener('update', (e) => {
        const data = JSON.parse(e.data)
        setEvents(prev => [data, ...prev].slice(0, 50))
        // Refresh state
        fetch(`${API}/firebase/state`).then(r => r.json()).then(setState).catch(() => {})
      })

      es.addEventListener('ping', () => {})
      es.onerror = () => { setSseConnected(false) }

      return () => es.close()
    } catch (e) {
      console.error('SSE error:', e)
    }
  }, [])

  const simulateSurge = async () => {
    try {
      const res = await fetch(`${API}/firebase/simulate/surge`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ zone_id: surgeZone, increase: surgeAmount }),
      })
      const data = await res.json()
      // Refresh state
      const stateRes = await fetch(`${API}/firebase/state`)
      setState(await stateRes.json())
      const eventsRes = await fetch(`${API}/firebase/events?limit=20`)
      const evData = await eventsRes.json()
      setEvents(evData.events || [])
    } catch (e) { console.error(e) }
  }

  const pushAlert = async (severity, message) => {
    try {
      await fetch(`${API}/firebase/alert`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ severity, message, action_required: severity === 'critical' }),
      })
      const eventsRes = await fetch(`${API}/firebase/events?limit=20`)
      const evData = await eventsRes.json()
      setEvents(evData.events || [])
    } catch (e) { console.error(e) }
  }

  const zones = state?.zones ? Object.values(state.zones) : []
  const volunteers = state?.volunteers ? Object.entries(state.volunteers) : []
  const alerts = state?.alerts || []

  if (loading) return <div className="loading-overlay"><div className="spinner" /><span>Connecting to Firebase...</span></div>

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Connection Status */}
      <div className="card animate-in" style={{
        borderColor: sseConnected ? 'rgba(16,185,129,0.2)' : 'rgba(245,158,11,0.2)',
        background: sseConnected ? 'rgba(16,185,129,0.04)' : 'rgba(245,158,11,0.04)',
      }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={{
              width: 10, height: 10, borderRadius: '50%',
              background: sseConnected ? '#10b981' : '#f59e0b',
              boxShadow: `0 0 8px ${sseConnected ? 'rgba(16,185,129,0.5)' : 'rgba(245,158,11,0.5)'}`,
            }} />
            <div>
              <div style={{ fontSize: '14px', fontWeight: 700 }}>
                Firebase Realtime Sync {sseConnected ? '— Connected' : '— Polling'}
              </div>
              <div style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}>
                {sseConnected ? 'SSE stream active. Changes broadcast in real-time.' : 'Polling mode. SSE connection pending.'}
              </div>
            </div>
          </div>
          <span style={{ fontSize: '10px', fontFamily: 'var(--font-mono)', color: 'var(--color-text-muted)' }}>
            Last: {state?.last_updated ? new Date(state.last_updated).toLocaleTimeString() : '—'}
          </span>
        </div>
      </div>

      {/* Simulation Controls */}
      <div className="card animate-in-delay-1">
        <div className="card-header">
          <span className="card-title">🎮 Simulation Controls</span>
        </div>
        <p style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginBottom: '16px' }}>
          Trigger simulated events to test real-time sync and crowd management reactions.
        </p>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'flex-end', flexWrap: 'wrap', marginBottom: '16px' }}>
          <div>
            <label style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontWeight: 700, display: 'block', marginBottom: '4px' }}>Zone</label>
            <select className="input select" value={surgeZone} onChange={e => setSurgeZone(e.target.value)} style={{ width: '120px' }}>
              {zones.map(z => <option key={z.id} value={z.id}>{z.id}</option>)}
            </select>
          </div>
          <div>
            <label style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontWeight: 700, display: 'block', marginBottom: '4px' }}>Fans</label>
            <input type="number" className="input" value={surgeAmount} onChange={e => setSurgeAmount(parseInt(e.target.value) || 0)}
              style={{ width: '100px' }} min="100" max="5000" step="500" />
          </div>
          <button className="btn btn-danger" onClick={simulateSurge}>🌊 Simulate Surge</button>
        </div>

        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <button className="btn btn-outline btn-sm" onClick={() => pushAlert('info', 'Half-time break — food courts open on all concourses.')}>
            📢 Half-time Alert
          </button>
          <button className="btn btn-outline btn-sm" onClick={() => pushAlert('warning', 'Weather advisory: Rain expected in 30 minutes. Cover areas preparing.')}>
            🌧️ Weather Alert
          </button>
          <button className="btn btn-outline btn-sm" onClick={() => pushAlert('critical', 'EMERGENCY: Medical incident reported at South Stand. Medical team dispatched.')}>
            🚨 Emergency Alert
          </button>
        </div>
      </div>

      {/* Live State - Volunteers */}
      <div className="card animate-in-delay-2">
        <div className="card-header">
          <span className="card-title">👥 Active Volunteers</span>
          <span className="badge badge-normal">{volunteers.length} deployed</span>
        </div>
        <div className="grid-3">
          {volunteers.map(([id, vol]) => (
            <div key={id} style={{
              padding: '10px 14px',
              background: 'rgba(255,255,255,0.02)',
              borderRadius: '8px',
              border: '1px solid var(--color-border)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                <span style={{ fontSize: '13px', fontWeight: 700 }}>{vol.name}</span>
                <span className={`badge ${vol.status === 'active' ? 'badge-normal' : 'badge-warning'}`}>{vol.status}</span>
              </div>
              <div style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
                Zone: {vol.zone} · Role: {vol.role?.replace('_', ' ')}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Alerts */}
      {alerts.length > 0 && (
        <div className="card animate-in-delay-3">
          <div className="card-header">
            <span className="card-title">🔔 Active Alerts</span>
            <span className="badge badge-warning">{alerts.length}</span>
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
            {alerts.slice().reverse().map((alert, i) => (
              <div key={i} style={{
                padding: '10px 14px',
                background: alert.severity === 'critical' ? 'rgba(239,68,68,0.06)' : alert.severity === 'warning' ? 'rgba(245,158,11,0.06)' : 'rgba(59,130,246,0.04)',
                borderRadius: '8px',
                border: `1px solid ${alert.severity === 'critical' ? 'rgba(239,68,68,0.15)' : alert.severity === 'warning' ? 'rgba(245,158,11,0.15)' : 'rgba(59,130,246,0.1)'}`,
              }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '4px' }}>
                  <span className={`badge badge-${alert.severity === 'critical' ? 'critical' : alert.severity === 'warning' ? 'warning' : 'elevated'}`}>
                    {alert.severity}
                  </span>
                  <span style={{ fontSize: '9px', fontFamily: 'var(--font-mono)', color: 'var(--color-text-muted)' }}>
                    {alert.timestamp ? new Date(alert.timestamp).toLocaleTimeString() : ''}
                  </span>
                </div>
                <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)' }}>{alert.message}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Event Log */}
      <div className="card">
        <div className="card-header">
          <span className="card-title">📜 Event Log</span>
          <span style={{ fontSize: '10px', fontFamily: 'var(--font-mono)', color: 'var(--color-text-muted)' }}>
            {events.length} events
          </span>
        </div>
        <div style={{ maxHeight: '300px', overflowY: 'auto', display: 'flex', flexDirection: 'column', gap: '4px' }}>
          {events.length === 0 ? (
            <div className="empty-state" style={{ padding: '24px' }}>
              <span className="empty-state-icon">📭</span>
              <span className="empty-state-text">No events yet. Use simulation controls above to generate events.</span>
            </div>
          ) : events.map((evt, i) => (
            <div key={i} style={{
              padding: '6px 10px',
              background: 'rgba(255,255,255,0.015)',
              borderRadius: '6px',
              fontSize: '11px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              borderLeft: `3px solid ${evt.type === 'alert' ? 'var(--color-danger)' : evt.type === 'simulation' ? 'var(--color-warning)' : 'var(--color-border)'}`,
            }}>
              <span style={{ color: 'var(--color-text-secondary)' }}>
                <span style={{ fontWeight: 700, color: 'var(--color-text-accent)', fontFamily: 'var(--font-mono)', marginRight: '8px' }}>
                  [{evt.type}]
                </span>
                {evt.message}
              </span>
              <span style={{ fontSize: '9px', fontFamily: 'var(--font-mono)', color: 'var(--color-text-muted)', whiteSpace: 'nowrap', marginLeft: '12px' }}>
                {evt.timestamp ? new Date(evt.timestamp).toLocaleTimeString() : ''}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
