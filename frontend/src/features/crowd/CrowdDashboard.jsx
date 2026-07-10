import { useState, useEffect, useCallback } from 'react'

const API = '/api'

function GaugeChart({ value, max = 100, size = 80, label }) {
  const pct = Math.min((value / max) * 100, 100)
  const risk = pct >= 90 ? 'critical' : pct >= 80 ? 'warning' : pct >= 60 ? 'elevated' : 'normal'
  const colors = { normal: '#10b981', elevated: '#3b82f6', warning: '#f59e0b', critical: '#ef4444' }
  const color = colors[risk]
  const r = (size - 10) / 2
  const circ = 2 * Math.PI * r
  const offset = circ - (pct / 100) * circ

  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '4px' }}>
      <svg width={size} height={size} style={{ transform: 'rotate(-90deg)' }}>
        <circle cx={size/2} cy={size/2} r={r} fill="none" stroke="rgba(255,255,255,0.06)" strokeWidth="6" />
        <circle cx={size/2} cy={size/2} r={r} fill="none" stroke={color} strokeWidth="6"
          strokeDasharray={circ} strokeDashoffset={offset} strokeLinecap="round"
          style={{ transition: 'stroke-dashoffset 0.8s cubic-bezier(0.34, 1.56, 0.64, 1)' }} />
      </svg>
      <div style={{ position: 'relative', marginTop: -size + 6, width: size, height: size - 6, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center' }}>
        <span style={{ fontFamily: 'var(--font-mono)', fontSize: '16px', fontWeight: 800, color }}>{pct.toFixed(0)}%</span>
      </div>
      {label && <span style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginTop: '2px' }}>{label}</span>}
    </div>
  )
}

function ZoneCard({ zone, onAnalyze }) {
  const risk = zone.risk_level || 'normal'
  const borderColors = { normal: 'var(--color-border)', elevated: 'rgba(59,130,246,0.3)', warning: 'rgba(245,158,11,0.3)', critical: 'rgba(239,68,68,0.4)' }
  const glows = { critical: '0 0 20px rgba(239,68,68,0.1)', warning: '0 0 15px rgba(245,158,11,0.08)', elevated: 'none', normal: 'none' }

  return (
    <div className="card animate-in" style={{ borderColor: borderColors[risk], boxShadow: glows[risk] }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <div style={{ fontSize: '13px', fontWeight: 700, color: 'var(--color-text-primary)', marginBottom: '2px' }}>{zone.id}</div>
          <div style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}>{zone.name}</div>
        </div>
        <span className={`badge badge-${risk}`}>{risk}</span>
      </div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginTop: '12px' }}>
        <GaugeChart value={zone.occupancy_pct || 0} size={70} />
        <div style={{ textAlign: 'right' }}>
          <div style={{ fontFamily: 'var(--font-mono)', fontSize: '13px', color: 'var(--color-text-secondary)' }}>
            {(zone.current_occupancy || 0).toLocaleString()} / {(zone.max_capacity || 0).toLocaleString()}
          </div>
          <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginTop: '4px' }}>
            Gates: {(zone.entry_gates || []).join(', ')}
          </div>
          {zone.accessibility && <span style={{ fontSize: '10px' }}>♿ Accessible</span>}
        </div>
      </div>
      <div className="progress-bar" style={{ marginTop: '12px' }}>
        <div className={`progress-fill ${risk}`} style={{ width: `${zone.occupancy_pct || 0}%` }} />
      </div>
    </div>
  )
}

function RecommendationCard({ analysis }) {
  const [expanded, setExpanded] = useState(false)
  if (!analysis || analysis.action_priority === 'low') return null
  const isCritical = analysis.action_priority === 'critical'

  return (
    <div className="card animate-in" style={{
      borderColor: isCritical ? 'rgba(239,68,68,0.3)' : 'rgba(245,158,11,0.3)',
      boxShadow: isCritical ? '0 0 20px rgba(239,68,68,0.08)' : 'none',
    }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '10px' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <span style={{ fontSize: '20px' }}>{isCritical ? '🚨' : '⚠️'}</span>
          <div>
            <div style={{ fontSize: '13px', fontWeight: 700 }}>{analysis.zone_id} — AI Recommendation</div>
            <div style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
              {analysis.occupancy_pct}% capacity · Target: {analysis.target_gate || 'N/A'}
            </div>
          </div>
        </div>
        <span className={`badge badge-${isCritical ? 'critical' : 'warning'}`}>{analysis.action_priority}</span>
      </div>

      <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)', lineHeight: 1.6, marginBottom: '10px' }}>
        {analysis.recommendation}
      </p>

      <div style={{ background: 'rgba(59,130,246,0.06)', padding: '10px 12px', borderRadius: '8px', marginBottom: '10px', border: '1px solid rgba(59,130,246,0.1)' }}>
        <div style={{ fontSize: '10px', color: 'var(--color-text-accent)', fontWeight: 700, marginBottom: '6px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          🧠 XAI Reasoning Explanation
        </div>
        <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)', lineHeight: 1.6 }}>
          {analysis.reasoning_explanation}
        </p>
      </div>

      <button className="btn btn-ghost btn-sm" onClick={() => setExpanded(!expanded)} style={{ width: '100%', fontSize: '11px' }}>
        {expanded ? '▲ Hide Reasoning Steps' : '▼ Show Reasoning Steps'}
      </button>

      {expanded && (
        <div className="reasoning-steps" style={{ marginTop: '10px' }}>
          {(analysis.reasoning_steps || []).map((step, i) => (
            <div key={i} className={`reasoning-step ${step.includes('CRITICAL') ? 'critical' : step.includes('WARNING') ? 'warning' : step.includes('ACCESSIBILITY') ? 'info' : ''}`}
              style={{ animationDelay: `${i * 0.1}s` }}>
              <span className="step-number">{i + 1}</span>
              <span>{step}</span>
            </div>
          ))}
        </div>
      )}

      {analysis.megaphone_script && expanded && (
        <div style={{ marginTop: '12px', padding: '10px', background: 'rgba(245,158,11,0.06)', borderRadius: '8px', border: '1px solid rgba(245,158,11,0.1)' }}>
          <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-warning)', marginBottom: '6px' }}>📢 MEGAPHONE SCRIPTS</div>
          {Object.entries(analysis.megaphone_script.scripts || {}).map(([lang, text]) => (
            <div key={lang} style={{ fontSize: '11px', color: 'var(--color-text-secondary)', marginBottom: '6px' }}>
              <span style={{ fontWeight: 700, color: 'var(--color-text-accent)', fontFamily: 'var(--font-mono)' }}>[{lang.toUpperCase()}]</span> {text}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default function CrowdDashboard() {
  const [zones, setZones] = useState([])
  const [gates, setGates] = useState([])
  const [analysis, setAnalysis] = useState(null)
  const [loading, setLoading] = useState(true)
  const [analyzing, setAnalyzing] = useState(false)

  const fetchData = useCallback(async () => {
    try {
      const [zRes, gRes] = await Promise.all([
        fetch(`${API}/crowd/zones`), fetch(`${API}/crowd/gates`)
      ])
      const zData = await zRes.json()
      const gData = await gRes.json()
      setZones(zData.zones || [])
      setGates(gData.gates || [])
    } catch (e) { console.error('Fetch error:', e) }
    finally { setLoading(false) }
  }, [])

  useEffect(() => { fetchData() }, [fetchData])

  const runLiveAnalysis = async () => {
    setAnalyzing(true)
    try {
      const res = await fetch(`${API}/crowd/analyze/live`)
      const data = await res.json()
      setAnalysis(data)
    } catch (e) { console.error('Analysis error:', e) }
    finally { setAnalyzing(false) }
  }

  const criticalZones = zones.filter(z => z.risk_level === 'critical')
  const warningZones = zones.filter(z => z.risk_level === 'warning')
  const totalOccupancy = zones.reduce((s, z) => s + (z.current_occupancy || 0), 0)
  const totalCapacity = zones.reduce((s, z) => s + (z.max_capacity || 0), 0)

  if (loading) return <div className="loading-overlay"><div className="spinner" /><span>Loading stadium data...</span></div>

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Stats Row */}
      <div className="grid-4 animate-in">
        <div className="card stat-card">
          <span className="stat-label">Total Occupancy</span>
          <span className="stat-value">{((totalOccupancy / totalCapacity) * 100).toFixed(1)}%</span>
          <span style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontFamily: 'var(--font-mono)' }}>
            {totalOccupancy.toLocaleString()} / {totalCapacity.toLocaleString()}
          </span>
        </div>
        <div className="card stat-card">
          <span className="stat-label">Critical Zones</span>
          <span className="stat-value" style={{ WebkitTextFillColor: criticalZones.length > 0 ? '#ef4444' : '#10b981' }}>
            {criticalZones.length}
          </span>
          <span style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
            {criticalZones.length > 0 ? '⚠️ Immediate action needed' : '✅ All clear'}
          </span>
        </div>
        <div className="card stat-card">
          <span className="stat-label">Warning Zones</span>
          <span className="stat-value" style={{ WebkitTextFillColor: warningZones.length > 0 ? '#f59e0b' : '#10b981' }}>
            {warningZones.length}
          </span>
          <span style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>Above 80% threshold</span>
        </div>
        <div className="card stat-card">
          <span className="stat-label">Active Gates</span>
          <span className="stat-value">{gates.filter(g => g.status === 'open').length}/{gates.length}</span>
          <span style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
            {gates.filter(g => g.status === 'restricted').length} restricted
          </span>
        </div>
      </div>

      {/* AI Analysis Button */}
      <div className="card animate-in-delay-1" style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '12px' }}>
        <div>
          <div style={{ fontSize: '14px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px' }}>
            🧠 XAI Crowd Reasoning Engine
          </div>
          <div style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginTop: '2px' }}>
            Analyze all zones with AI reasoning. Generates explainable recommendations with step-by-step logic.
          </div>
        </div>
        <button className="btn btn-primary" onClick={runLiveAnalysis} disabled={analyzing}>
          {analyzing ? <><div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} /> Analyzing...</> : '⚡ Run AI Analysis'}
        </button>
      </div>

      {/* AI Recommendations */}
      {analysis && (
        <div className="animate-in-delay-2" style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
          <div className="card" style={{ background: 'rgba(59,130,246,0.06)', borderColor: 'rgba(59,130,246,0.15)' }}>
            <div style={{ fontSize: '13px', fontWeight: 700, marginBottom: '6px', display: 'flex', alignItems: 'center', gap: '8px' }}>
              📋 Stadium Situation Summary
            </div>
            <p style={{ fontSize: '12px', lineHeight: 1.7, color: 'var(--color-text-secondary)' }}>{analysis.summary}</p>
          </div>
          {(analysis.zone_analyses || []).filter(a => a.action_priority !== 'low').map(a => (
            <RecommendationCard key={a.zone_id} analysis={a} />
          ))}
        </div>
      )}

      {/* Zone Grid */}
      <div>
        <h2 style={{ fontSize: '15px', fontWeight: 700, marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          🏟️ Stadium Zones
        </h2>
        <div className="grid-3">
          {zones.map(zone => <ZoneCard key={zone.id} zone={zone} />)}
        </div>
      </div>

      {/* Gates Grid */}
      <div>
        <h2 style={{ fontSize: '15px', fontWeight: 700, marginBottom: '12px', display: 'flex', alignItems: 'center', gap: '8px' }}>
          🚪 Gate Status
        </h2>
        <div className="grid-4">
          {gates.map(gate => (
            <div key={gate.id} className="card animate-in" style={{
              borderColor: gate.status === 'closed' ? 'rgba(239,68,68,0.3)' : gate.status === 'restricted' ? 'rgba(245,158,11,0.3)' : 'var(--color-border)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '8px' }}>
                <span style={{ fontWeight: 700, fontSize: '13px' }}>{gate.id}</span>
                <span className={`badge ${gate.status === 'open' ? 'badge-normal' : gate.status === 'restricted' ? 'badge-warning' : 'badge-critical'}`}>
                  {gate.status}
                </span>
              </div>
              <div style={{ fontSize: '11px', color: 'var(--color-text-muted)', marginBottom: '6px' }}>{gate.name}</div>
              <div style={{ display: 'flex', justifyContent: 'space-between', fontSize: '11px', color: 'var(--color-text-secondary)' }}>
                <span>Queue: {gate.current_queue}</span>
                <span>Wait: {gate.estimated_wait_min > 0 ? `${gate.estimated_wait_min} min` : '—'}</span>
              </div>
              <div style={{ display: 'flex', gap: '6px', marginTop: '6px', flexWrap: 'wrap' }}>
                {gate.accessibility && <span style={{ fontSize: '9px', padding: '1px 6px', background: 'rgba(59,130,246,0.1)', borderRadius: '4px', color: 'var(--color-info)' }}>♿ Accessible</span>}
                {gate.metro_link && <span style={{ fontSize: '9px', padding: '1px 6px', background: 'rgba(139,92,246,0.1)', borderRadius: '4px', color: '#8b5cf6' }}>🚇 Metro</span>}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
