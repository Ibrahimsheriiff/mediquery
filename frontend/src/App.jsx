import { useState } from 'react'
import './index.css'

const SAMPLES = [
  'What is the first line treatment for hypertension?',
  'What medications are used to treat type 2 diabetes?',
  'How is depression treated with medication?',
  'What are the guidelines for managing anxiety disorders?',
]

export default function App() {
  const [question, setQuestion] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)

  const ask = async (q) => {
    const text = q || question
    if (!text.trim() || loading) return
    setLoading(true)
    setError(null)
    setResult(null)
    try {
      const res = await fetch('/api/v1/query', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: text }),
      })
      if (!res.ok) throw new Error(`Error ${res.status}`)
      const data = await res.json()
      setResult(data)
    } catch (e) {
      setError(e.message)
    } finally {
      setLoading(false)
    }
  }

  const reset = () => {
    setResult(null)
    setQuestion('')
    setError(null)
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>

      {/* Header */}
      <header style={{
        background: 'var(--surface)',
        borderBottom: '0.5px solid var(--border)',
        padding: '0 32px',
        height: 56,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
      }}>
        <span style={{ fontFamily: 'var(--serif)', fontSize: 20 }}>MediQuery</span>
        <span style={{ fontSize: 12, color: 'var(--text-hint)' }}>
          BioBERT · LangChain · ChromaDB
        </span>
      </header>

      {/* Main */}
      <main style={{ flex: 1, maxWidth: 720, margin: '0 auto', width: '100%', padding: '48px 24px' }}>

        {/* Disclaimer */}
        <div style={{
          background: '#fef3c7',
          border: '0.5px solid #fcd34d',
          borderRadius: 'var(--radius)',
          padding: '10px 14px',
          marginBottom: 28,
          fontSize: 12,
          color: '#92400e',
        }}>
          ⚕ For informational purposes only. Not a substitute for professional medical advice.
        </div>

        {/* Search box */}
        {!result && (
          <div style={{ animation: 'fadeUp 0.3s ease' }}>
            <h2 style={{
              fontFamily: 'var(--serif)',
              fontSize: 32,
              fontWeight: 400,
              marginBottom: 8,
              lineHeight: 1.2,
            }}>
              Ask a clinical question.
            </h2>
            <p style={{ color: 'var(--text-muted)', marginBottom: 28, fontSize: 15 }}>
              Answers grounded in PubMed literature with citations.
            </p>

            <div style={{
              background: 'var(--surface)',
              border: '0.5px solid var(--border)',
              borderRadius: 'var(--radius-lg)',
              padding: '12px 14px',
              marginBottom: 16,
            }}>
              <textarea
                value={question}
                onChange={e => setQuestion(e.target.value)}
                onKeyDown={e => { if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); ask() } }}
                placeholder="e.g. What are the first-line treatments for hypertension?"
                rows={3}
                style={{
                  width: '100%', resize: 'none', border: 'none', outline: 'none',
                  fontFamily: 'var(--sans)', fontSize: 15, color: 'var(--text)',
                  background: 'transparent', lineHeight: 1.6,
                }}
              />
              <div style={{ display: 'flex', justifyContent: 'flex-end', marginTop: 8 }}>
                <button
                  onClick={() => ask()}
                  disabled={!question.trim() || loading}
                  style={{
                    background: question.trim() && !loading ? 'var(--accent)' : 'var(--border)',
                    color: question.trim() && !loading ? '#fff' : 'var(--text-hint)',
                    border: 'none', borderRadius: 8,
                    padding: '8px 20px', fontSize: 13,
                    cursor: question.trim() && !loading ? 'pointer' : 'default',
                    fontFamily: 'var(--sans)',
                  }}
                >
                  {loading ? 'Searching...' : 'Ask'}
                </button>
              </div>
            </div>

            {/* Sample questions */}
            <p style={{ fontSize: 11, color: 'var(--text-hint)', textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 8 }}>
              Try asking
            </p>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
              {SAMPLES.map((q, i) => (
                <button key={i} onClick={() => { setQuestion(q); ask(q) }}
                  style={{
                    textAlign: 'left', background: 'var(--surface)',
                    border: '0.5px solid var(--border)', borderRadius: 'var(--radius)',
                    padding: '10px 14px', fontSize: 13, color: 'var(--text-muted)',
                    cursor: 'pointer', fontFamily: 'var(--sans)',
                  }}>
                  {q}
                </button>
              ))}
            </div>
          </div>
        )}

        {/* Loading */}
        {loading && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10, animation: 'fadeUp 0.2s ease' }}>
            {['Embedding with BioBERT...', 'Searching ChromaDB...', 'Generating answer...'].map((msg, i) => (
              <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div style={{
                  width: 6, height: 6, borderRadius: '50%',
                  background: 'var(--accent)',
                  animation: `pulse 1.2s ease infinite`,
                  animationDelay: `${i * 0.3}s`,
                }} />
                <span style={{ fontSize: 13, color: 'var(--text-muted)' }}>{msg}</span>
              </div>
            ))}
          </div>
        )}

        {/* Error */}
        {error && (
          <div style={{
            background: '#fef2f2', border: '0.5px solid #fca5a5',
            borderRadius: 'var(--radius)', padding: '12px 16px', marginBottom: 16,
          }}>
            <p style={{ fontSize: 13, color: '#991b1b' }}>Error: {error}</p>
          </div>
        )}

        {/* Result */}
        {result && (
          <div style={{ animation: 'fadeUp 0.3s ease' }}>
            <p style={{ fontSize: 11, color: 'var(--text-hint)', textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 6 }}>Question</p>
            <p style={{ fontSize: 15, fontWeight: 500, marginBottom: 24 }}>{result.question}</p>

            <p style={{ fontSize: 11, color: 'var(--text-hint)', textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 10 }}>Answer</p>
            <div style={{
              background: 'var(--surface)',
              border: '0.5px solid var(--border)',
              borderLeft: '3px solid var(--accent)',
              borderRadius: 'var(--radius)',
              padding: '16px 18px',
              fontSize: 15, lineHeight: 1.7,
              marginBottom: 28,
              whiteSpace: 'pre-wrap',
            }}>
              {result.answer}
            </div>

            {result.sources?.length > 0 && (
              <>
                <p style={{ fontSize: 11, color: 'var(--text-hint)', textTransform: 'uppercase', letterSpacing: '0.07em', marginBottom: 10 }}>
                  Sources ({result.sources.length})
                </p>
                <div style={{ display: 'flex', flexDirection: 'column', gap: 8, marginBottom: 28 }}>
                  {result.sources.map((src, i) => (
                    <a key={i} href={src.source} target="_blank" rel="noopener noreferrer"
                      style={{
                        display: 'block', padding: '12px 14px',
                        background: 'var(--surface)',
                        border: '0.5px solid var(--border)',
                        borderRadius: 'var(--radius)',
                        textDecoration: 'none', color: 'inherit',
                      }}>
                      <p style={{ fontSize: 13, fontWeight: 500, marginBottom: 4 }}>{src.title}</p>
                      <p style={{ fontSize: 12, color: 'var(--text-muted)', marginBottom: 4 }}>{src.snippet}</p>
                      <div style={{ display: 'flex', gap: 10 }}>
                        {src.pmid && <span style={{ fontSize: 11, color: 'var(--accent)' }}>PMID: {src.pmid}</span>}
                        {src.year && <span style={{ fontSize: 11, color: 'var(--text-hint)' }}>{src.year}</span>}
                      </div>
                    </a>
                  ))}
                </div>
              </>
            )}

            <button onClick={reset} style={{
              fontSize: 13, color: 'var(--text-muted)',
              background: 'var(--surface)',
              border: '0.5px solid var(--border)',
              borderRadius: 7, padding: '8px 14px',
              cursor: 'pointer', fontFamily: 'var(--sans)',
            }}>
              ← Ask another question
            </button>
          </div>
        )}
      </main>

      <footer style={{
        borderTop: '0.5px solid var(--border)',
        padding: '14px 32px',
        display: 'flex', justifyContent: 'space-between',
      }}>
        <span style={{ fontSize: 12, color: 'var(--text-hint)' }}>MediQuery</span>
        <span style={{ fontSize: 12, color: 'var(--text-hint)' }}>Sources: PubMed / NCBI</span>
      </footer>
    </div>
  )
}