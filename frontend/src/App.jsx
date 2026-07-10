import { useState, useEffect, useCallback } from 'react'
import './index.css'
import Sidebar from './components/Sidebar'
import Header from './components/Header'
import CrowdDashboard from './features/crowd/CrowdDashboard'
import TranslatePanel from './features/translate/TranslatePanel'
import AccessibilityPanel from './features/accessibility/AccessibilityPanel'
import EvaluatorPanel from './features/evaluator/EvaluatorPanel'
import FirebasePanel from './features/firebase/FirebasePanel'

const VIEWS = {
  crowd: { id: 'crowd', label: 'Crowd Monitor', icon: '📊', component: CrowdDashboard },
  translate: { id: 'translate', label: 'Translator', icon: '🌐', component: TranslatePanel },
  accessibility: { id: 'accessibility', label: 'Accessibility', icon: '♿', component: AccessibilityPanel },
  evaluator: { id: 'evaluator', label: 'Evaluator', icon: '🧪', component: EvaluatorPanel },
  firebase: { id: 'firebase', label: 'Live Sync', icon: '🔄', component: FirebasePanel },
}

export default function App() {
  const [activeView, setActiveView] = useState('crowd')
  const [sidebarOpen, setSidebarOpen] = useState(window.innerWidth > 1024)
  const [connectionStatus, setConnectionStatus] = useState('connected')

  useEffect(() => {
    const handleResize = () => {
      if (window.innerWidth <= 768) setSidebarOpen(false)
    }
    window.addEventListener('resize', handleResize)
    return () => window.removeEventListener('resize', handleResize)
  }, [])

  // Simulate connection check
  useEffect(() => {
    const interval = setInterval(() => {
      setConnectionStatus('connected')
    }, 10000)
    return () => clearInterval(interval)
  }, [])

  const ActiveComponent = VIEWS[activeView]?.component || CrowdDashboard

  const handleNavClick = useCallback((viewId) => {
    setActiveView(viewId)
    if (window.innerWidth <= 768) setSidebarOpen(false)
  }, [])

  return (
    <div className={`app-layout ${sidebarOpen ? 'sidebar-open' : ''}`}>
      <Sidebar
        views={VIEWS}
        activeView={activeView}
        onNavigate={handleNavClick}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(p => !p)}
      />
      <Header
        activeView={VIEWS[activeView]}
        connectionStatus={connectionStatus}
        onMenuToggle={() => setSidebarOpen(p => !p)}
      />
      <main className="app-main">
        <ActiveComponent />
      </main>
    </div>
  )
}
