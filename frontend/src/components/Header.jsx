import { useState, useEffect } from 'react'

export default function Header({ activeView, connectionStatus, onMenuToggle }) {
  const [time, setTime] = useState(new Date())

  useEffect(() => {
    const timer = setInterval(() => setTime(new Date()), 1000)
    return () => clearInterval(timer)
  }, [])

  return (
    <header style={{
      position: 'fixed',
      top: 0,
      right: 0,
      left: 0,
      height: 'var(--header-height)',
      background: 'rgba(8, 14, 30, 0.85)',
      backdropFilter: 'blur(20px)',
      borderBottom: '1px solid var(--color-border)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      padding: '0 20px 0 80px',
      zIndex: 90,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <button
          onClick={onMenuToggle}
          style={{
            background: 'transparent',
            border: 'none',
            color: 'var(--color-text-secondary)',
            fontSize: '20px',
            cursor: 'pointer',
            padding: '4px 8px',
            borderRadius: '6px',
          }}
          aria-label="Toggle menu"
        >
          ☰
        </button>
        <div>
          <h1 style={{
            fontSize: '15px',
            fontWeight: 700,
            color: 'var(--color-text-primary)',
            display: 'flex',
            alignItems: 'center',
            gap: '8px',
          }}>
            {activeView?.icon} {activeView?.label || 'Dashboard'}
          </h1>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '16px' }}>
        {/* Live Clock */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 12px',
          background: 'rgba(255,255,255,0.04)',
          borderRadius: '8px',
          border: '1px solid var(--color-border)',
        }}>
          <span style={{ fontSize: '11px', color: 'var(--color-text-muted)' }}>🕐</span>
          <span style={{
            fontFamily: 'var(--font-mono)',
            fontSize: '12px',
            fontWeight: 600,
            color: 'var(--color-text-secondary)',
            letterSpacing: '0.02em',
          }}>
            {time.toLocaleTimeString('en-US', { hour12: false })}
          </span>
        </div>

        {/* Connection Status */}
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '6px',
          padding: '4px 12px',
          background: connectionStatus === 'connected' ? 'rgba(16, 185, 129, 0.08)' : 'rgba(239, 68, 68, 0.08)',
          borderRadius: '8px',
          border: `1px solid ${connectionStatus === 'connected' ? 'rgba(16, 185, 129, 0.2)' : 'rgba(239, 68, 68, 0.2)'}`,
        }}>
          <div style={{
            width: 7,
            height: 7,
            borderRadius: '50%',
            background: connectionStatus === 'connected' ? '#10b981' : '#ef4444',
            boxShadow: connectionStatus === 'connected' ? '0 0 6px rgba(16,185,129,0.5)' : '0 0 6px rgba(239,68,68,0.5)',
          }} />
          <span style={{ fontSize: '11px', fontWeight: 600, color: connectionStatus === 'connected' ? '#10b981' : '#ef4444' }}>
            {connectionStatus === 'connected' ? 'Live' : 'Offline'}
          </span>
        </div>

        {/* Volunteer Avatar */}
        <div style={{
          width: 32,
          height: 32,
          borderRadius: '50%',
          background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '13px',
          fontWeight: 700,
          color: 'white',
          border: '2px solid rgba(59, 130, 246, 0.3)',
        }}>
          VP
        </div>
      </div>
    </header>
  )
}
