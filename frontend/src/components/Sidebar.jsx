import { useState } from 'react'

const styles = {
  sidebar: (isOpen) => ({
    position: 'fixed',
    top: 0,
    left: 0,
    bottom: 0,
    width: isOpen ? 'var(--sidebar-width)' : 'var(--sidebar-collapsed)',
    background: 'rgba(8, 14, 30, 0.95)',
    backdropFilter: 'blur(20px)',
    borderRight: '1px solid var(--color-border)',
    display: 'flex',
    flexDirection: 'column',
    transition: 'width var(--transition-base)',
    zIndex: 100,
    overflow: 'hidden',
  }),
  logo: {
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '16px',
    borderBottom: '1px solid var(--color-border)',
    minHeight: 'var(--header-height)',
  },
  logoIcon: {
    width: 36,
    height: 36,
    borderRadius: '10px',
    background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)',
    display: 'flex',
    alignItems: 'center',
    justifyContent: 'center',
    fontSize: '18px',
    flexShrink: 0,
  },
  logoText: {
    display: 'flex',
    flexDirection: 'column',
    overflow: 'hidden',
    whiteSpace: 'nowrap',
  },
  logoTitle: {
    fontSize: '14px',
    fontWeight: 800,
    letterSpacing: '-0.02em',
    background: 'linear-gradient(135deg, #f0f4ff, #60a5fa)',
    WebkitBackgroundClip: 'text',
    WebkitTextFillColor: 'transparent',
  },
  logoSub: {
    fontSize: '9px',
    color: 'var(--color-text-muted)',
    textTransform: 'uppercase',
    letterSpacing: '0.08em',
    fontWeight: 600,
  },
  nav: {
    flex: 1,
    padding: '12px 8px',
    display: 'flex',
    flexDirection: 'column',
    gap: '4px',
  },
  navItem: (active) => ({
    display: 'flex',
    alignItems: 'center',
    gap: '12px',
    padding: '10px 12px',
    borderRadius: '10px',
    cursor: 'pointer',
    transition: 'all 150ms ease',
    background: active ? 'rgba(59, 130, 246, 0.12)' : 'transparent',
    color: active ? 'var(--color-fifa-blue-light)' : 'var(--color-text-secondary)',
    border: active ? '1px solid rgba(59, 130, 246, 0.2)' : '1px solid transparent',
    fontSize: '13px',
    fontWeight: active ? 600 : 500,
    whiteSpace: 'nowrap',
    overflow: 'hidden',
  }),
  navIcon: {
    fontSize: '18px',
    width: '28px',
    textAlign: 'center',
    flexShrink: 0,
  },
  footer: {
    padding: '12px 16px',
    borderTop: '1px solid var(--color-border)',
    overflow: 'hidden',
  },
  statusDot: (connected) => ({
    width: 8,
    height: 8,
    borderRadius: '50%',
    background: connected ? '#10b981' : '#ef4444',
    boxShadow: connected ? '0 0 8px rgba(16, 185, 129, 0.5)' : '0 0 8px rgba(239, 68, 68, 0.5)',
    flexShrink: 0,
  }),
  mobileOverlay: {
    position: 'fixed',
    inset: 0,
    background: 'rgba(0,0,0,0.5)',
    zIndex: 99,
  },
}

export default function Sidebar({ views, activeView, onNavigate, isOpen, onToggle }) {
  const isMobile = typeof window !== 'undefined' && window.innerWidth <= 768

  return (
    <>
      {isMobile && isOpen && <div style={styles.mobileOverlay} onClick={onToggle} />}
      <aside style={{
        ...styles.sidebar(isOpen),
        ...(isMobile && !isOpen ? { transform: 'translateX(-100%)' } : {}),
        ...(isMobile && isOpen ? { width: 'var(--sidebar-width)' } : {}),
      }}>
        <div style={styles.logo}>
          <div style={styles.logoIcon}>⚡</div>
          {isOpen && (
            <div style={styles.logoText}>
              <span style={styles.logoTitle}>VibePilot</span>
              <span style={styles.logoSub}>FIFA World Cup 2026</span>
            </div>
          )}
        </div>

        <nav style={styles.nav}>
          <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', padding: '8px 12px', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700, whiteSpace: 'nowrap' }}>
            {isOpen ? 'Operations' : ''}
          </div>
          {Object.values(views).map(view => (
            <div
              key={view.id}
              id={`nav-${view.id}`}
              style={styles.navItem(activeView === view.id)}
              onClick={() => onNavigate(view.id)}
              onMouseEnter={e => { if (activeView !== view.id) e.currentTarget.style.background = 'rgba(255,255,255,0.04)' }}
              onMouseLeave={e => { if (activeView !== view.id) e.currentTarget.style.background = 'transparent' }}
              role="button"
              tabIndex={0}
              aria-label={view.label}
            >
              <span style={styles.navIcon}>{view.icon}</span>
              {isOpen && <span>{view.label}</span>}
            </div>
          ))}
        </nav>

        <div style={styles.footer}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div style={styles.statusDot(true)} />
            {isOpen && (
              <div style={{ overflow: 'hidden' }}>
                <div style={{ fontSize: '11px', fontWeight: 600, color: 'var(--color-text-primary)', whiteSpace: 'nowrap' }}>System Online</div>
                <div style={{ fontSize: '9px', color: 'var(--color-text-muted)', whiteSpace: 'nowrap' }}>Cloud Run · Firebase Active</div>
              </div>
            )}
          </div>
        </div>
      </aside>
    </>
  )
}
