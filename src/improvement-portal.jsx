import React, {useEffect, useRef, useState} from 'react';
import {X} from 'lucide-react';
import './improvement-portal.css';
import {useDismissOutside} from './use-dismiss-outside';

export default function ImprovementPortal({api, open, onClose, trigger}) {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [busy, setBusy] = useState(false);
  const [feedback, setFeedback] = useState(null);
  const sending = useRef(false);
  const heading = useRef(null);
  const panel = useRef(null);
  useDismissOutside(panel,open,()=>onClose(false),trigger);

  useEffect(() => {
    if (open) heading.current?.focus();
  }, [open]);

  async function submit(event) {
    event.preventDefault();
    if (sending.current) return;
    if (!title.trim() || !description.trim()) {
      setFeedback({error: true, message: 'Preencha o título e a descrição.'});
      return;
    }

    sending.current = true;
    setBusy(true);
    setFeedback(null);
    try {
      await api('/api/improvements', {title: title.trim(), description: description.trim()});
      setTitle('');
      setDescription('');
      setFeedback({error: false, message: 'O servidor de e-mail aceitou sua sugestão para envio.'});
    } catch (error) {
      setFeedback({error: true, message: error.message});
    } finally {
      setBusy(false);
      sending.current = false;
    }
  }

  return <section ref={panel} id="improvement-card" className="improvement-portal" role="dialog"
    aria-labelledby="improvement-heading" hidden={!open} onKeyDown={event => {
      if (event.key === 'Escape') {
        event.stopPropagation();
        onClose();
      }
    }}>
    <header className="improvement-card-header">
      <h2 id="improvement-heading" tabIndex={-1} ref={heading}>Sugerir melhoria</h2>
      <button type="button" className="improvement-close" onClick={onClose}
        aria-label="Fechar sugestão"><X size={18} aria-hidden="true" /></button>
    </header>
    <form onSubmit={submit}>
      <label htmlFor="improvement-title">Título</label>
      <input id="improvement-title" required maxLength={120} value={title}
        disabled={busy} onChange={event => setTitle(event.target.value)} />
      <label htmlFor="improvement-description">Descrição</label>
      <textarea id="improvement-description" required maxLength={5000} rows={3}
        placeholder="O que você mudaria e como isso ajudaria no dia a dia?"
        value={description} disabled={busy} onChange={event => setDescription(event.target.value)} />
      <button type="submit" className="primary" disabled={busy}>{busy ? 'Enviando…' : 'Enviar sugestão'}</button>
      {feedback && <p className={feedback.error ? 'error' : 'improvement-success'}
        role={feedback.error ? 'alert' : 'status'}>{feedback.message}</p>}
    </form>
  </section>;
}
