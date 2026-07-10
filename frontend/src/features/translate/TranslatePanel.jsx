import { useState } from 'react'

const API = '/api'

const LANGUAGES = [
  { code: 'en', name: 'English', flag: '🇬🇧' },
  { code: 'es', name: 'Spanish', flag: '🇪🇸' },
  { code: 'pt', name: 'Portuguese', flag: '🇧🇷' },
  { code: 'ar', name: 'Arabic (MSA)', flag: '🇸🇦' },
  { code: 'ar_MA', name: 'Moroccan Arabic', flag: '🇲🇦' },
  { code: 'fr', name: 'French', flag: '🇫🇷' },
]

const SAMPLE_PHRASES = [
  { text: "Where is the bathroom?", label: "Standard Request" },
  { text: "I need medical help immediately! Someone collapsed!", label: "Medical Emergency" },
  { text: "¿Dónde está mi asiento?", label: "Spanish - Seat Query" },
  { text: "فين التواليت عافاك؟", label: "Moroccan Arabic - Bathroom" },
  { text: "My child is lost! Please help me find her!", label: "Lost Child Emergency" },
  { text: "Where is the exit?", label: "Exit Query" },
]

export default function TranslatePanel() {
  const [inputText, setInputText] = useState('')
  const [targetLang, setTargetLang] = useState('es')
  const [result, setResult] = useState(null)
  const [announcement, setAnnouncement] = useState(null)
  const [loading, setLoading] = useState(false)
  const [announcementLoading, setAnnouncementLoading] = useState(false)
  const [activeTab, setActiveTab] = useState('translate')

  const handleTranslate = async () => {
    if (!inputText.trim()) return
    setLoading(true)
    try {
      const res = await fetch(`${API}/translate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: inputText, target_language: targetLang }),
      })
      setResult(await res.json())
    } catch (e) { console.error(e) }
    finally { setLoading(false) }
  }

  const handleAnnouncement = async () => {
    if (!inputText.trim()) return
    setAnnouncementLoading(true)
    try {
      const res = await fetch(`${API}/translate/announcement`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: inputText, context: 'crowd_control' }),
      })
      setAnnouncement(await res.json())
    } catch (e) { console.error(e) }
    finally { setAnnouncementLoading(false) }
  }

  const speakText = (text, lang) => {
    if ('speechSynthesis' in window) {
      const u = new SpeechSynthesisUtterance(text)
      u.lang = lang === 'ar_MA' ? 'ar' : lang
      u.rate = 0.9
      window.speechSynthesis.speak(u)
    }
  }

  const urgencyColors = { emergency: '#ef4444', elevated: '#f59e0b', standard: '#10b981' }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
      {/* Tabs */}
      <div className="tabs">
        <button className={`tab ${activeTab === 'translate' ? 'active' : ''}`} onClick={() => setActiveTab('translate')}>
          🌐 Translation
        </button>
        <button className={`tab ${activeTab === 'announcement' ? 'active' : ''}`} onClick={() => setActiveTab('announcement')}>
          📢 Megaphone Scripts
        </button>
      </div>

      {/* Input Section */}
      <div className="card animate-in">
        <div className="card-header">
          <span className="card-title">🌐 Contextual Translation Engine</span>
        </div>

        {/* Sample Phrases */}
        <div style={{ marginBottom: '16px' }}>
          <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginBottom: '8px', textTransform: 'uppercase', fontWeight: 700, letterSpacing: '0.05em' }}>
            Quick Test Phrases
          </div>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
            {SAMPLE_PHRASES.map((p, i) => (
              <button key={i} className="btn btn-outline btn-sm" onClick={() => setInputText(p.text)}
                style={{ fontSize: '10px' }}>
                {p.label}
              </button>
            ))}
          </div>
        </div>

        <textarea
          className="input textarea"
          placeholder="Type or paste text to translate... The AI will detect the language and urgency automatically."
          value={inputText}
          onChange={e => setInputText(e.target.value)}
          rows={4}
          id="translate-input"
        />

        <div style={{ display: 'flex', gap: '12px', marginTop: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <label style={{ fontSize: '11px', color: 'var(--color-text-muted)', fontWeight: 600 }}>Target:</label>
            <select className="input select" value={targetLang} onChange={e => setTargetLang(e.target.value)}
              style={{ width: 'auto', minWidth: '180px' }} id="target-language-select">
              {LANGUAGES.map(l => <option key={l.code} value={l.code}>{l.flag} {l.name}</option>)}
            </select>
          </div>
          <div style={{ display: 'flex', gap: '8px' }}>
            <button className="btn btn-primary" onClick={handleTranslate} disabled={loading || !inputText.trim()}>
              {loading ? <><div className="spinner" style={{ width: 14, height: 14, borderWidth: 2 }} /> Translating...</> : '⚡ Translate'}
            </button>
            <button className="btn btn-outline" onClick={handleAnnouncement} disabled={announcementLoading || !inputText.trim()}>
              {announcementLoading ? 'Generating...' : '📢 Generate Announcement'}
            </button>
          </div>
        </div>
      </div>

      {/* Translation Result */}
      {result && activeTab === 'translate' && (
        <div className="card animate-in" style={{ borderColor: 'rgba(59,130,246,0.2)' }}>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '12px', flexWrap: 'wrap', gap: '8px' }}>
            <div style={{ fontSize: '13px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '8px' }}>
              Translation Result
              <span className="badge" style={{
                background: `${urgencyColors[result.urgency?.level]}15`,
                color: urgencyColors[result.urgency?.level],
              }}>
                {result.urgency?.label || 'Standard'}
              </span>
            </div>
            <div style={{ fontSize: '10px', color: 'var(--color-text-muted)' }}>
              {result.source_language?.name} → {result.target_language?.name}
              {result.source_language?.confidence && ` (${(result.source_language.confidence * 100).toFixed(0)}% confidence)`}
            </div>
          </div>

          {/* Urgency Assessment */}
          {result.urgency?.level !== 'standard' && (
            <div style={{
              padding: '10px 14px',
              background: `${urgencyColors[result.urgency?.level]}10`,
              borderRadius: '8px',
              border: `1px solid ${urgencyColors[result.urgency?.level]}30`,
              marginBottom: '12px',
            }}>
              <div style={{ fontSize: '11px', fontWeight: 700, color: urgencyColors[result.urgency?.level], marginBottom: '4px' }}>
                {result.urgency?.level === 'emergency' ? '🚨 EMERGENCY DETECTED' : '⚠️ ELEVATED CONCERN'}
              </div>
              <div style={{ fontSize: '11px', color: 'var(--color-text-secondary)' }}>
                {result.urgency?.action_required}
              </div>
              {result.urgency?.matched_keywords?.length > 0 && (
                <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginTop: '4px' }}>
                  Trigger keywords: {result.urgency.matched_keywords.join(', ')}
                </div>
              )}
            </div>
          )}

          {/* Translated Text */}
          <div style={{ padding: '14px', background: 'rgba(255,255,255,0.03)', borderRadius: '10px', border: '1px solid var(--color-border)', marginBottom: '12px' }}>
            <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginBottom: '6px', fontWeight: 600 }}>ORIGINAL</div>
            <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)', marginBottom: '14px' }}>{result.original_text}</p>
            <div style={{ fontSize: '10px', color: 'var(--color-text-accent)', marginBottom: '6px', fontWeight: 600 }}>TRANSLATED ({result.target_language?.name})</div>
            <p style={{ fontSize: '15px', fontWeight: 600, color: 'var(--color-text-primary)', lineHeight: 1.6 }}>{result.translated_text}</p>
            <button className="btn btn-ghost btn-sm" style={{ marginTop: '8px' }}
              onClick={() => speakText(result.translated_text, result.target_language?.code)}>
              🔊 Speak
            </button>
          </div>

          {/* Cultural Notes */}
          {result.cultural_notes?.length > 0 && (
            <div>
              <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', fontWeight: 700, marginBottom: '6px', textTransform: 'uppercase' }}>
                📝 Cultural Context Notes
              </div>
              {result.cultural_notes.map((note, i) => (
                <div key={i} style={{ fontSize: '11px', color: 'var(--color-text-secondary)', padding: '6px 10px', background: 'rgba(139,92,246,0.06)', borderRadius: '6px', marginBottom: '4px', borderLeft: '3px solid rgba(139,92,246,0.3)' }}>
                  {note}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Announcement Result */}
      {announcement && activeTab === 'announcement' && (
        <div className="card animate-in">
          <div className="card-header">
            <span className="card-title">📢 Megaphone Announcement Scripts</span>
            <span className={`badge badge-${announcement.urgency?.level === 'emergency' ? 'critical' : 'normal'}`}>
              {announcement.urgency?.level}
            </span>
          </div>
          <div style={{ fontSize: '10px', color: 'var(--color-text-muted)', marginBottom: '12px' }}>
            Delivery order: {(announcement.delivery_order || []).join(' → ')}
          </div>
          {Object.entries(announcement.scripts || {}).map(([lang, text]) => {
            const langInfo = LANGUAGES.find(l => l.code === lang) || { flag: '🌐', name: lang }
            return (
              <div key={lang} style={{ padding: '12px', background: 'rgba(255,255,255,0.02)', borderRadius: '8px', marginBottom: '8px', border: '1px solid var(--color-border)' }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '6px' }}>
                  <span style={{ fontSize: '12px', fontWeight: 700, display: 'flex', alignItems: 'center', gap: '6px' }}>
                    {langInfo.flag} {langInfo.name}
                  </span>
                  <button className="btn btn-ghost btn-sm" onClick={() => speakText(text, lang)} style={{ fontSize: '10px' }}>
                    🔊 Play
                  </button>
                </div>
                <p style={{ fontSize: '13px', color: 'var(--color-text-secondary)', lineHeight: 1.6 }}>{text}</p>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
