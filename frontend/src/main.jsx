import React, { useEffect, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ShieldCheck, Mic, MicOff, Volume2, VolumeX, Languages, AlertTriangle, LockKeyhole, ArrowRight, Sparkles, MessageCircle, Activity, RotateCcw } from 'lucide-react';
import './style.css';

const API = '/api';
const LANGUAGES = [
  { code: 'en-IN', label: 'English', short: 'EN' },
  { code: 'ta-IN', label: 'தமிழ்', short: 'TA' },
  { code: 'hi-IN', label: 'हिन्दी', short: 'HI' },
];
const EXAMPLES = [
  'Someone called me asking for my UPI PIN to receive money.',
  'A caller says my bank account will be blocked unless I share an OTP.',
  'They asked me to install AnyDesk and share my phone screen.',
  'I received a message asking me to update my KYC through a link.',
];

function App() {
  const [language, setLanguage] = useState('en-IN');
  const [input, setInput] = useState('');
  const [listening, setListening] = useState(false);
  const [busy, setBusy] = useState(false);
  const [speaking, setSpeaking] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [history, setHistory] = useState([]);
  const recognitionRef = useRef(null);

  const selectedLanguage = LANGUAGES.find(item => item.code === language) || LANGUAGES[0];

  useEffect(() => {
    return () => {
      if (recognitionRef.current) recognitionRef.current.stop();
      if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    };
  }, []);

  function startListening() {
    setError('');
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRecognition) {
      setError('Voice recognition is not available in this browser. Try Chrome, or type your description below.');
      return;
    }
    const recognition = new SpeechRecognition();
    recognition.lang = language;
    recognition.continuous = false;
    recognition.interimResults = true;
    recognition.maxAlternatives = 1;
    recognition.onstart = () => setListening(true);
    recognition.onresult = event => {
      let transcript = '';
      for (let i = event.resultIndex; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript;
      }
      setInput(transcript);
    };
    recognition.onerror = event => {
      setListening(false);
      const messages = {
        'not-allowed': 'Microphone permission was denied. Allow microphone access in browser settings.',
        'no-speech': 'No speech detected. Please try again in a quieter place.',
        'audio-capture': 'No microphone was found. Check your device microphone.',
        'network': 'Speech recognition service is unavailable. You can type instead.',
      };
      setError(messages[event.error] || 'Voice recognition stopped. Please try again or type your message.');
    };
    recognition.onend = () => setListening(false);
    recognitionRef.current = recognition;
    try { recognition.start(); } catch { setError('Could not start the microphone. Please try again.'); }
  }

  function stopListening() {
    if (recognitionRef.current) recognitionRef.current.stop();
    setListening(false);
  }

  async function analyze() {
    if (!input.trim()) {
      setError('Tell VOIZ what happened, or choose an example below.');
      return;
    }
    setBusy(true);
    setError('');
    try {
      const response = await fetch(`${API}/analyze`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ text: input.trim(), language: language.startsWith('ta') ? 'ta' : 'en' }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || 'Analysis could not be completed.');
      setResult(data);
      setHistory(previous => [{ text: input.trim(), level: data.risk_level, time: new Date().toLocaleTimeString() }, ...previous].slice(0, 5));
    } catch (err) {
      setError(`${err.message} Check that the VOIZ service is running and try again.`);
    } finally {
      setBusy(false);
    }
  }

  function speakResponse() {
    if (!result?.spoken_response || !('speechSynthesis' in window)) {
      setError('Speech playback is not supported on this device. Read the guidance on screen.');
      return;
    }
    window.speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(result.spoken_response);
    utterance.lang = language;
    utterance.rate = 0.92;
    utterance.onstart = () => setSpeaking(true);
    utterance.onend = () => setSpeaking(false);
    utterance.onerror = () => setSpeaking(false);
    window.speechSynthesis.speak(utterance);
  }

  function stopSpeaking() {
    window.speechSynthesis?.cancel();
    setSpeaking(false);
  }

  function reset() {
    setInput('');
    setResult(null);
    setError('');
    stopSpeaking();
  }

  const level = result?.risk_level?.toLowerCase() || '';

  return (
    <div className="app-shell">
      <header className="topbar">
        <a className="brand" href="#" aria-label="VOIZ home"><span className="brand-mark"><Activity size={21}/></span><span>VOIZ<span className="brand-dot">.</span></span></a>
        <div className="top-pill"><span className="live-dot"></span> DIGITAL SAFETY COMPANION</div>
      </header>

      <main className="layout">
        <section className="hero">
          <div className="eyebrow"><Sparkles size={15}/> YOUR VOICE. YOUR SAFETY.</div>
          <h1>Speak up.<br/><span>Stay protected.</span></h1>
          <p className="hero-copy">Describe a suspicious call, message or payment request. VOIZ helps you understand the warning signs in a language you know.</p>
          <div className="trust-row"><span><ShieldCheck size={16}/> Privacy-conscious</span><span><LockKeyhole size={16}/> No OTP or PIN needed</span></div>
        </section>

        <section className="workspace">
          <div className="panel main-panel">
            <div className="panel-heading">
              <div><div className="section-kicker">LET'S TALK</div><h2>What happened?</h2></div>
              <div className="language-select"><Languages size={16}/><select value={language} onChange={e => setLanguage(e.target.value)} aria-label="Choose language">{LANGUAGES.map(item => <option key={item.code} value={item.code}>{item.label}</option>)}</select></div>
            </div>
            <p className="helper">Speak naturally. You can use English, தமிழ் or हिन्दी. Mixed-language speech depends on your browser's speech engine.</p>
            <div className={`mic-stage ${listening ? 'is-listening' : ''}`}>
              <div className="sound-rings"><span></span><span></span><span></span></div>
              <button className={`mic-button ${listening ? 'active' : ''}`} onClick={listening ? stopListening : startListening} aria-label={listening ? 'Stop listening' : 'Start voice input'}>
                {listening ? <MicOff size={30}/> : <Mic size={30}/>}
              </button>
              <div className="mic-caption">{listening ? 'Listening… speak now' : 'Tap to speak'}</div>
              <div className="mic-subcaption">{listening ? 'Tap again when you are done' : 'Your microphone stays off until you tap'}</div>
            </div>
            <label className="input-label" htmlFor="story">YOUR DESCRIPTION</label>
            <textarea id="story" value={input} onChange={e => setInput(e.target.value)} maxLength={3000} placeholder="Example: Someone called and asked me to share an OTP to stop my bank account from being blocked…" />
            <div className="input-footer"><span>{input.length}/3000 characters</span><button className="text-button" onClick={() => setInput('')} disabled={!input}>Clear</button></div>
            {error && <div className="error-box" role="alert"><AlertTriangle size={17}/>{error}</div>}
            <button className="analyze-button" onClick={analyze} disabled={busy || !input.trim()}>{busy ? 'Checking warning signs…' : 'Check for warning signs'} <ArrowRight size={18}/></button>
            <div className="privacy-note"><LockKeyhole size={14}/> Never enter an actual OTP, PIN, password or full card number.</div>
          </div>

          <div className="side-column">
            <div className="panel result-panel">
              <div className="section-kicker">YOUR SAFETY CHECK</div>
              {!result ? (
                <div className="empty-result">
                  <div className="empty-icon"><ShieldCheck size={34}/></div>
                  <h3>Your result will appear here</h3>
                  <p>Tell VOIZ what happened to see a risk assessment and practical next steps.</p>
                  <div className="result-placeholder"><span></span><span></span><span></span></div>
                </div>
              ) : (
                <div className="result-content">
                  <div className={`risk-badge ${level}`}><span className="risk-dot"></span>{result.risk_level} RISK <small>Score {result.score}/10</small></div>
                  <h3>{result.category}</h3>
                  <p className="result-summary">{result.summary}</p>
                  {result.signals?.length > 0 && <div className="signal-list">{result.signals.map(signal => <div className="signal-item" key={signal.code}><AlertTriangle size={16}/><div><strong>{signal.label}</strong><p>{signal.explanation}</p></div></div>)}</div>}
                  <div className="advice-box"><strong>What you should do</strong>{result.recommendations.map((item, index) => <p key={index}><span>✓</span>{item}</p>)}</div>
                  <div className="spoken-box"><p>{result.spoken_response}</p><button onClick={speaking ? stopSpeaking : speakResponse}>{speaking ? <VolumeX size={17}/> : <Volume2 size={17}/>} {speaking ? 'Stop' : 'Listen'}</button></div>
                  <p className="disclaimer">{result.disclaimer}</p>
                  <button className="reset-button" onClick={reset}><RotateCcw size={15}/> Check another situation</button>
                </div>
              )}
            </div>

            <div className="panel examples-panel">
              <div className="section-kicker">TRY A SAMPLE</div>
              <h3>Explore common situations</h3>
              {EXAMPLES.map((example, index) => <button className="example-button" key={index} onClick={() => { setInput(example); setResult(null); setError(''); }}><MessageCircle size={15}/><span>{example}</span><ArrowRight size={14}/></button>)}
            </div>
            {history.length > 0 && <div className="panel history-panel"><div className="section-kicker">RECENT CHECKS</div>{history.map((item, index) => <div className="history-item" key={index}><span className={`history-level ${item.level.toLowerCase()}`}></span><span>{item.text.slice(0, 55)}{item.text.length > 55 ? '…' : ''}</span><time>{item.time}</time></div>)}</div>}
          </div>
        </section>

        <section className="bottom-note"><ShieldCheck size={18}/><p><strong>Pause. Verify. Protect.</strong> VOIZ offers prototype guidance, not a guarantee. When money or account access is involved, verify directly with your bank or service provider.</p></section>
      </main>
      <footer><span>VOIZ © 2026</span><span>Built for a safer, more inclusive digital India.</span></footer>
    </div>
  );
}

createRoot(document.getElementById('root')).render(<App />);
