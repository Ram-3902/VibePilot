import { useState, useRef } from 'react'

const API = '/api'

export default function EvaluatorPanel() {
  const [file, setFile] = useState(null)
  const [csvPreview, setCsvPreview] = useState(null)
  const [result, setResult] = useState(null)
  const [loading, setLoading] = useState(false)
  const [dragOver, setDragOver] = useState(false)
  const fileRef = useRef(null)

  const handleFile = (f) => {
    if (!f || !f.name.endsWith('.csv')) return
    setFile(f)
    setResult(null)
    // Preview CSV
    const reader = new FileReader()
    reader.onload = (e) => {
      const text = e.target.result
      const lines = text.trim().split('\n')
      const headers = lines[0].split(',').map(h => h.trim())
      const rows = lines.slice(1).map(l => l.split(',').map(c => c.trim()))
      setCsvPreview({ headers, rows })
    }
    reader.readAsText(f)
  }

  const handleDrop = (e) => {
    e.preventDefault()
    setDragOver(false)
    if (e.dataTransfer.files.length > 0) handleFile(e.dataTransfer.files[0])
  }

  const runAnalysis = async () => {
    if (!file) return
    setLoading(true)
    try {
      const formData = new FormData()
      formData.append('file', file)
      const res = await fetch(`${API}/crowd/analyze`, { method: 'POST', body: formData })
      setResult(await res.json())
    } catch (e) { console.error(e) }
    finally { setLoading(false) }
  }

  const downloadSample = () => {
    const csv = `Zone_ID,Current_Occupancy,Max_Capacity,Language_Detected,Special_Assistance_Required
Z-A1,8500,10000,English,No
Z-A2,7200,10000,Spanish,No
Z-B1,9200,10000,Arabic,Yes
Z-B2,4100,10000,Portuguese,No
Z-C1,8800,10000,Moroccan_Arabic,No
Z-C2,3200,10000,French,Yes
Z-D1,6500,10000,English,No
Z-D2,9500,10000,Spanish,Yes
Z-E1,2800,10000,Arabic,No
Z-E2,7800,10000,Portuguese,No
Z-F1,9100,10000,Moroccan_Arabic,Yes
Z-F2,5500,10000,French,No`
    const blob = new Blob([csv], { type: 'text/csv' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'sample_telemetry.csv'
    a.click()
    URL.revokeObjectURL(url)
  }

  const exportJSON = () => {
    if (!result) return
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: 'application/json' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'xai_analysis_results.json'
    a.click()
    URL.revokeObjectURL(url)
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Header */}
      <div className="card animate-in" style={{ borderColor: 'rgba(139,92,246,0.2)', background: 'linear-gradient(135deg, rgba(139,92,246,0.06), rgba(59,130,246,0.04))' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
          <span style={{ fontSize: '28px' }}>🧪</span>
          <div>
            <h2 style={{ fontSize: '18px', fontWeight: 800, background: 'linear-gradient(135deg, #f0f4ff, #8b5cf6)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
              Evaluator Testing Panel
            </h2>
            <p style={{ fontSize: '12px', color: 'var(--color-text-muted)' }}>
              Upload stadium telemetry CSV to live-test the XAI reasoning engine
            </p>
          </div>
        </div>
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap' }}>
          <span style={{ fontSize: '10px', padding: '3px 10px', background: 'rgba(59,130,246,0.1)', borderRadius: '20px', color: 'var(--color-info)', border: '1px solid rgba(59,130,246,0.15)' }}>
            Binary Search O(log n)
          </span>
          <span style={{ fontSize: '10px', padding: '3px 10px', background: 'rgba(16,185,129,0.1)', borderRadius: '20px', color: 'var(--color-success)', border: '1px solid rgba(16,185,129,0.15)' }}>
            XAI Reasoning Engine
          </span>
          <span style={{ fontSize: '10px', padding: '3px 10px', background: 'rgba(245,158,11,0.1)', borderRadius: '20px', color: 'var(--color-warning)', border: '1px solid rgba(245,158,11,0.15)' }}>
            80% Threshold Logic
          </span>
        </div>
      </div>

      {/* Upload Zone */}
      <div className="card animate-in-delay-1">
        <div className="card-header">
          <span className="card-title">📂 CSV Upload</span>
          <button className="btn btn-outline btn-sm" onClick={downloadSample}>📥 Download Sample CSV</button>
        </div>

        <div
          className={`upload-zone ${dragOver ? 'drag-over' : ''}`}
          onDragOver={e => { e.preventDefault(); setDragOver(true) }}
          onDragLeave={() => setDragOver(false)}
          onDrop={handleDrop}
          onClick={() => fileRef.current?.click()}
          id="csv-upload-zone"
        >
          <input ref={fileRef} type="file" accept=".csv" style={{ display: 'none' }}
            onChange={e => handleFile(e.target.files[0])} />
          <div style={{ fontSize: '40px', marginBottom: '8px', opacity: 0.5 }}>📊</div>
          <div style={{ fontSize: '14px', fontWeight: 600, color: 'var(--color-text-secondary)', marginBottom: '4px' }}>
            {file ? file.name : 'Drop CSV file here or click to upload'}
          </div>
          <div style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}>
            Schema: Zone_ID, Current_Occupancy, Max_Capacity, Language_Detected, Special_Assistance_Required
          </div>
        </div>

        {/* CSV Preview */}
        {csvPreview && (
          <div style={{ marginTop: '16px', overflowX: 'auto' }}>
            <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-text-muted)', marginBottom: '8px', textTransform: 'uppercase' }}>
              📋 Data Preview ({csvPreview.rows.length} rows)
            </div>
            <table style={{ width: '100%', borderCollapse: 'collapse', fontSize: '11px' }}>
              <thead>
                <tr>{csvPreview.headers.map((h, i) => (
                  <th key={i} style={{ padding: '8px 12px', textAlign: 'left', background: 'rgba(59,130,246,0.08)', color: 'var(--color-text-accent)', fontWeight: 700, borderBottom: '1px solid var(--color-border)', fontSize: '10px', textTransform: 'uppercase', letterSpacing: '0.05em' }}>{h}</th>
                ))}</tr>
              </thead>
              <tbody>
                {csvPreview.rows.map((row, i) => (
                  <tr key={i} style={{ borderBottom: '1px solid var(--color-border)' }}>
                    {row.map((cell, j) => {
                      const isOccupancy = csvPreview.headers[j]?.includes('Occupancy')
                      const isCapacity = csvPreview.headers[j]?.includes('Capacity')
                      let pct = null
                      if (isOccupancy && csvPreview.headers.findIndex(h => h.includes('Capacity')) >= 0) {
                        const capIdx = csvPreview.headers.findIndex(h => h.includes('Max_Capacity'))
                        pct = capIdx >= 0 ? (parseInt(cell) / parseInt(row[capIdx])) * 100 : null
                      }
                      return (
                        <td key={j} style={{
                          padding: '8px 12px',
                          color: pct && pct >= 90 ? '#ef4444' : pct && pct >= 80 ? '#f59e0b' : 'var(--color-text-secondary)',
                          fontFamily: (isOccupancy || isCapacity) ? 'var(--font-mono)' : 'inherit',
                          fontWeight: pct && pct >= 80 ? 700 : 400,
                        }}>
                          {cell}
                        </td>
                      )
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {file && (
          <div style={{ marginTop: '16px', display: 'flex', gap: '8px' }}>
            <button className="btn btn-primary btn-lg" onClick={runAnalysis} disabled={loading} id="run-analysis-btn">
              {loading ? <><div className="spinner" style={{ width: 16, height: 16, borderWidth: 2 }} /> Running XAI Analysis...</> : '⚡ Run AI Analysis'}
            </button>
            <button className="btn btn-ghost" onClick={() => { setFile(null); setCsvPreview(null); setResult(null) }}>
              Clear
            </button>
          </div>
        )}
      </div>

      {/* Analysis Results */}
      {result && (
        <div className="animate-in" style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Summary */}
          <div className="card" style={{ borderColor: 'rgba(59,130,246,0.2)' }}>
            <div className="card-header">
              <span className="card-title">📋 Analysis Results</span>
              <button className="btn btn-outline btn-sm" onClick={exportJSON}>📤 Export JSON</button>
            </div>

            <div className="grid-4" style={{ marginBottom: '16px' }}>
              <div className="stat-card">
                <span className="stat-label">Zones Analyzed</span>
                <span className="stat-value" style={{ fontSize: '20px' }}>{result.zones_analyzed}</span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Critical</span>
                <span className="stat-value" style={{ fontSize: '20px', WebkitTextFillColor: result.critical_zones > 0 ? '#ef4444' : '#10b981' }}>
                  {result.critical_zones}
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Warning</span>
                <span className="stat-value" style={{ fontSize: '20px', WebkitTextFillColor: result.warning_zones > 0 ? '#f59e0b' : '#10b981' }}>
                  {result.warning_zones}
                </span>
              </div>
              <div className="stat-card">
                <span className="stat-label">Overall</span>
                <span className="stat-value" style={{ fontSize: '20px' }}>{result.overall_occupancy_pct}%</span>
              </div>
            </div>

            <div style={{ padding: '12px', background: 'rgba(59,130,246,0.06)', borderRadius: '8px', border: '1px solid rgba(59,130,246,0.1)' }}>
              <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-text-accent)', marginBottom: '4px' }}>STADIUM SUMMARY</div>
              <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)', lineHeight: 1.7 }}>{result.summary}</p>
            </div>
          </div>

          {/* Per-Zone Analyses */}
          {(result.zone_analyses || []).map(analysis => (
            <div key={analysis.zone_id} className="card" style={{
              borderColor: analysis.action_priority === 'critical' ? 'rgba(239,68,68,0.25)' : analysis.action_priority === 'high' ? 'rgba(245,158,11,0.25)' : 'var(--color-border)',
            }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '10px', flexWrap: 'wrap', gap: '8px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  <span style={{ fontSize: '18px' }}>{analysis.action_priority === 'critical' ? '🚨' : analysis.action_priority === 'high' ? '⚠️' : '✅'}</span>
                  <div>
                    <div style={{ fontSize: '14px', fontWeight: 700 }}>{analysis.zone_id}</div>
                    <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontFamily: 'var(--font-mono)' }}>
                      {analysis.occupancy_pct}% · {analysis.language_detected} · {analysis.special_assistance ? '♿ Assistance Required' : 'Standard'}
                    </div>
                  </div>
                </div>
                <span className={`badge badge-${analysis.risk_level}`}>{analysis.risk_level}</span>
              </div>

              {analysis.recommendation && (
                <p style={{ fontSize: '12px', color: 'var(--color-text-secondary)', lineHeight: 1.6, marginBottom: '10px', padding: '8px 12px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px' }}>
                  <strong style={{ color: 'var(--color-text-primary)' }}>Recommendation:</strong> {analysis.recommendation}
                </p>
              )}

              {analysis.reasoning_explanation && (
                <div style={{ padding: '10px 12px', background: 'rgba(59,130,246,0.05)', borderRadius: '8px', border: '1px solid rgba(59,130,246,0.1)', marginBottom: '10px' }}>
                  <div style={{ fontSize: '10px', fontWeight: 700, color: 'var(--color-text-accent)', marginBottom: '4px' }}>🧠 XAI REASONING</div>
                  <p style={{ fontSize: '11px', color: 'var(--color-text-secondary)', lineHeight: 1.6 }}>{analysis.reasoning_explanation}</p>
                </div>
              )}

              {analysis.reasoning_steps?.length > 0 && (
                <div className="reasoning-steps">
                  {analysis.reasoning_steps.map((step, i) => (
                    <div key={i} className={`reasoning-step ${step.includes('CRITICAL') ? 'critical' : step.includes('WARNING') ? 'warning' : step.includes('ACCESSIBILITY') ? 'info' : step.includes('LANGUAGE') ? 'info' : ''}`}>
                      <span className="step-number">{i + 1}</span>
                      <span style={{ fontSize: '11px' }}>{step}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
