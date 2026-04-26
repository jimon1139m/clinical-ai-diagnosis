import React, { useState, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Upload, Stethoscope, Activity, FileWarning, RefreshCw,
  AlertTriangle, ShieldCheck, Info, User, Zap, ChevronRight
} from 'lucide-react';
import axios from 'axios';

const API_BASE = 'http://127.0.0.1:5000';

const TRIAGE_CONFIG = {
  Emergency: { color: '#ef4444', bg: 'rgba(239,68,68,0.15)', border: '#ef4444', icon: AlertTriangle, label: '🚨 EMERGENCY — Call 911 Now' },
  'See Doctor': { color: '#f59e0b', bg: 'rgba(245,158,11,0.15)', border: '#f59e0b', icon: ShieldCheck, label: '⚠️ See a Doctor Soon' },
  'Self-Care': { color: '#22c55e', bg: 'rgba(34,197,94,0.15)', border: '#22c55e', icon: ShieldCheck, label: '✅ Self-Care at Home' },
};

const QUICK_SYMPTOMS = [
  'Fever', 'Cough', 'Chest Pain', 'Shortness of breath',
  'Fatigue', 'Nausea', 'Headache', 'Joint pain', 'Rash', 'Diarrhea',
];

function ConfidenceBar({ value, color = '#06b6d4' }) {
  const pct = Math.min(Math.max(value, 0), 100);
  return (
    <div style={{ background: 'rgba(255,255,255,0.06)', borderRadius: 9999, overflow: 'hidden', height: 8 }}>
      <motion.div
        initial={{ width: 0 }}
        animate={{ width: `${pct}%` }}
        transition={{ duration: 1, ease: 'easeOut', delay: 0.2 }}
        style={{ height: '100%', background: `linear-gradient(90deg, ${color}, ${color}88)`, borderRadius: 9999 }}
      />
    </div>
  );
}

function TriageBadge({ triage }) {
  const cfg = TRIAGE_CONFIG[triage] || TRIAGE_CONFIG['See Doctor'];
  const Icon = cfg.icon;
  return (
    <div style={{
      background: cfg.bg, border: `1px solid ${cfg.border}`,
      borderRadius: 12, padding: '1rem 1.5rem',
      display: 'flex', alignItems: 'center', gap: '0.75rem',
      color: cfg.color, fontWeight: 700, fontSize: '1rem',
      marginBottom: '1.5rem',
    }}>
      <Icon size={22} />
      {cfg.label}
    </div>
  );
}

function StepsList({ steps }) {
  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
      {steps.map((step, i) => (
        <motion.div
          key={i}
          initial={{ opacity: 0, x: -15 }}
          animate={{ opacity: 1, x: 0 }}
          transition={{ delay: i * 0.1 }}
          style={{
            display: 'flex', alignItems: 'flex-start', gap: '0.6rem',
            background: 'rgba(255,255,255,0.04)', borderRadius: 8,
            padding: '0.6rem 0.8rem', fontSize: '0.9rem', color: '#cbd5e1'
          }}
        >
          <ChevronRight size={15} style={{ color: '#06b6d4', marginTop: 2, flexShrink: 0 }} />
          {step}
        </motion.div>
      ))}
    </div>
  );
}

function Top3Badges({ top3 }) {
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem', marginBottom: '1rem' }}>
      {top3.map((item, i) => (
        <div key={i} style={{
          background: i === 0 ? 'rgba(6,182,212,0.15)' : 'rgba(255,255,255,0.06)',
          border: `1px solid ${i === 0 ? '#06b6d4' : 'rgba(255,255,255,0.1)'}`,
          borderRadius: 9999, padding: '0.3rem 0.8rem',
          fontSize: '0.8rem', color: i === 0 ? '#06b6d4' : '#94a3b8',
          fontWeight: i === 0 ? 700 : 400,
        }}>
          {item.disease} — {item.confidence}%
        </div>
      ))}
    </div>
  );
}

function ResultCard({ result, onReset }) {
  const [activeTab, setActiveTab] = useState('overview');
  const tabs = [
    { id: 'overview', label: 'Overview' },
    { id: 'steps', label: 'Next Steps' },
    { id: 'risk', label: 'Risk Factors' },
  ];

  return (
    <motion.div
      key="result"
      initial={{ opacity: 0, y: 24 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      className="glass-panel result-card"
    >
      {/* Header */}
      <div style={{ textAlign: 'center', marginBottom: '1.5rem' }}>
        <div style={{ fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '3px', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>
          {result.mode === 'xray' ? '🔬 Radiology Report' : '🩺 Clinical Analysis'}
        </div>
        <h2 className="disease-name" style={{ fontSize: 'clamp(1.8rem, 4vw, 2.5rem)', margin: '0.5rem 0' }}>
          {result.disease}
        </h2>

        {/* Confidence */}
        <div style={{ color: 'var(--text-muted)', fontSize: '0.9rem', marginBottom: '0.75rem' }}>
          AI Confidence: <span style={{ color: '#fff', fontWeight: 700 }}>{result.confidence}%</span>
        </div>
        <ConfidenceBar value={result.confidence} />

        {result.low_confidence && (
          <div style={{ marginTop: '0.75rem', fontSize: '0.8rem', color: '#f59e0b', display: 'flex', alignItems: 'center', justifyContent: 'center', gap: '0.4rem' }}>
            <Info size={14} /> Low confidence — please provide more detailed symptoms
          </div>
        )}
      </div>

      {/* Top 3 Differential */}
      {result.top3 && result.top3.length > 1 && (
        <div style={{ marginBottom: '1.5rem' }}>
          <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem', textTransform: 'uppercase', letterSpacing: '1px' }}>
            Differential Diagnosis
          </div>
          <Top3Badges top3={result.top3} />
        </div>
      )}

      {/* Triage */}
      {result.triage && <TriageBadge triage={result.triage} />}

      {/* Specialist */}
      {result.specialist && (
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.6rem', marginBottom: '1.5rem', color: '#a78bfa', fontWeight: 600, fontSize: '0.95rem' }}>
          <User size={18} /> Recommended Specialist: {result.specialist}
        </div>
      )}

      {/* Tabs */}
      <div style={{ display: 'flex', gap: '0.5rem', marginBottom: '1rem' }}>
        {tabs.map(tab => (
          <button
            key={tab.id}
            onClick={() => setActiveTab(tab.id)}
            style={{
              padding: '0.4rem 1rem', borderRadius: 9999, border: 'none', cursor: 'pointer',
              fontSize: '0.82rem', fontWeight: 600, transition: 'all 0.2s',
              background: activeTab === tab.id ? 'rgba(6,182,212,0.2)' : 'rgba(255,255,255,0.06)',
              color: activeTab === tab.id ? '#06b6d4' : '#94a3b8',
            }}
          >
            {tab.label}
          </button>
        ))}
      </div>

      <AnimatePresence mode="wait">
        {activeTab === 'overview' && (
          <motion.div key="ov" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <p style={{ color: '#cbd5e1', lineHeight: 1.7, fontSize: '0.95rem', marginBottom: '1rem' }}>
              {result.overview}
            </p>
            {result.heatmap && (
              <div style={{ textAlign: 'center' }}>
                <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginBottom: '0.5rem' }}>Grad-CAM Heatmap</div>
                <img src={`data:image/jpeg;base64,${result.heatmap}`} alt="Grad-CAM" className="heatmap-img" />
              </div>
            )}
          </motion.div>
        )}
        {activeTab === 'steps' && (
          <motion.div key="steps" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <StepsList steps={result.immediate_steps || []} />
          </motion.div>
        )}
        {activeTab === 'risk' && (
          <motion.div key="risk" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }}>
            <div style={{ display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
              {(result.risk_factors || []).map((rf, i) => (
                <span key={i} style={{
                  background: 'rgba(167,139,250,0.12)', border: '1px solid rgba(167,139,250,0.3)',
                  borderRadius: 9999, padding: '0.3rem 0.9rem', fontSize: '0.82rem', color: '#c4b5fd'
                }}>
                  {rf}
                </span>
              ))}
              {(!result.risk_factors || result.risk_factors.length === 0) && (
                <span style={{ color: 'var(--text-muted)', fontSize: '0.9rem' }}>No specific risk factors listed.</span>
              )}
            </div>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Disclaimer */}
      <div style={{
        marginTop: '1.5rem', padding: '0.75rem 1rem',
        background: 'rgba(245,158,11,0.08)', border: '1px solid rgba(245,158,11,0.2)',
        borderRadius: 10, fontSize: '0.78rem', color: '#fbbf24', lineHeight: 1.5,
      }}>
        ⚕️ <strong>Medical Disclaimer:</strong> This AI analysis is for informational purposes only and does not replace professional medical advice. Always consult a qualified healthcare provider for diagnosis and treatment.
      </div>

      <button
        className="btn-primary"
        style={{ margin: '1.5rem auto 0', maxWidth: 220, background: 'rgba(255,255,255,0.08)', color: '#fff' }}
        onClick={onReset}
      >
        <RefreshCw size={16} /> Run Another Analysis
      </button>
    </motion.div>
  );
}

function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState('');
  const [symptoms, setSymptoms] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const fileInputRef = useRef(null);

  const handleDrag = (e) => {
    e.preventDefault(); e.stopPropagation();
    if (e.type === 'dragenter' || e.type === 'dragover') setIsDragging(true);
    else if (e.type === 'dragleave') setIsDragging(false);
  };

  const handleDrop = (e) => {
    e.preventDefault(); e.stopPropagation(); setIsDragging(false);
    if (e.dataTransfer.files?.[0]) handleFile(e.dataTransfer.files[0]);
  };

  const handleFile = (f) => {
    if (!f.type.startsWith('image/')) { setError('Please upload an image file (JPG, PNG).'); return; }
    setFile(f);
    const reader = new FileReader();
    reader.onload = (e) => setPreview(e.target.result);
    reader.readAsDataURL(f);
  };

  const addTag = (tag) => setSymptoms(prev => prev ? `${prev}, ${tag}` : tag);

  const submitXray = async () => {
    if (!file) return;
    setLoading(true); setError(''); setResult(null);
    const fd = new FormData(); fd.append('xray', file);
    try { const res = await axios.post(`${API_BASE}/predict-xray`, fd); setResult(res.data); }
    catch (err) { setError(err.response?.data?.error || 'Failed to process X-Ray.'); }
    finally { setLoading(false); }
  };

  const submitSymptoms = async () => {
    if (symptoms.length < 5) { setError('Please describe your symptoms in more detail.'); return; }
    setLoading(true); setError(''); setResult(null);
    const fd = new FormData(); fd.append('symptoms', symptoms);
    try { const res = await axios.post(`${API_BASE}/predict-symptoms`, fd); setResult(res.data); }
    catch (err) { setError(err.response?.data?.error || 'Failed to analyze symptoms.'); }
    finally { setLoading(false); }
  };

  const reset = () => { setResult(null); setFile(null); setPreview(''); setSymptoms(''); setError(''); };

  return (
    <div className="app-container">
      <motion.header initial={{ y: -50, opacity: 0 }} animate={{ y: 0, opacity: 1 }} transition={{ duration: 0.8 }}>
        <h1>MediAI</h1>
        <p className="subtitle">Clinical-Grade AI Medical Diagnosis System</p>
        <div style={{ display: 'flex', gap: '0.5rem', justifyContent: 'center', flexWrap: 'wrap', marginTop: '0.5rem' }}>
          {['40+ Diseases', '1890 Samples', '99.2% Accuracy', 'Clinical Triage'].map(b => (
            <span key={b} style={{ fontSize: '0.72rem', padding: '0.2rem 0.7rem', borderRadius: 9999, background: 'rgba(6,182,212,0.12)', border: '1px solid rgba(6,182,212,0.3)', color: '#67e8f9' }}>
              {b}
            </span>
          ))}
        </div>
      </motion.header>

      <AnimatePresence mode="wait">
        {error && (
          <motion.div initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="glass-panel" style={{ padding: '1rem', color: '#f87171', borderLeft: '4px solid #ef4444', display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
            <FileWarning size={20} /> {error}
          </motion.div>
        )}

        {!result ? (
          <motion.div key="inputs" initial={{ opacity: 0, scale: 0.97 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.97 }} className="main-grid">
            {/* X-Ray Card */}
            <div className="glass-panel card">
              <div className="card-title"><Upload className="upload-icon" /> X-Ray Diagnosis</div>
              <div className={`upload-zone ${isDragging ? 'drag-active' : ''}`}
                onDragEnter={handleDrag} onDragLeave={handleDrag} onDragOver={handleDrag} onDrop={handleDrop}
                onClick={() => fileInputRef.current?.click()}>
                <input type="file" ref={fileInputRef} style={{ display: 'none' }} accept="image/*"
                  onChange={e => e.target.files[0] && handleFile(e.target.files[0])} />
                {preview
                  ? <img src={preview} alt="X-Ray Preview" className="preview-image" />
                  : <><Upload size={48} className="upload-icon" /><p className="upload-text">Drag & drop your X-Ray<br /><span>or click to browse</span></p></>
                }
              </div>
              <button className="btn-primary" onClick={submitXray} disabled={!file || loading}>
                {loading && file ? <RefreshCw className="spin" size={18} /> : <Activity size={18} />} Analyze Scan
              </button>
            </div>

            {/* Symptom Checker Card */}
            <div className="glass-panel card">
              <div className="card-title"><Stethoscope style={{ color: 'var(--accent-purple)' }} /> Symptom Checker</div>
              <div className="symptom-input-wrapper">
                <textarea
                  placeholder="Describe your symptoms in natural language... e.g. 'I have had a fever, severe headache, and stiff neck for 2 days'"
                  value={symptoms} onChange={e => setSymptoms(e.target.value)}
                />
                <div className="quick-tags">
                  {QUICK_SYMPTOMS.map(tag => (
                    <span key={tag} className="tag" onClick={() => addTag(tag)}>{tag}</span>
                  ))}
                </div>
              </div>
              <button className="btn-primary" style={{ background: 'linear-gradient(135deg, var(--accent-purple), #d8b4fe)' }}
                onClick={submitSymptoms} disabled={!symptoms || loading}>
                {loading && !file ? <RefreshCw className="spin" size={18} /> : <Zap size={18} />} Analyze Symptoms
              </button>
            </div>
          </motion.div>
        ) : (
          <ResultCard key="result" result={result} onReset={reset} />
        )}
      </AnimatePresence>
    </div>
  );
}

export default App;
