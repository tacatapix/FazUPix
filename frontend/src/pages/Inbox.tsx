import { FormEvent, useEffect, useMemo, useRef, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Send, Sparkles, FileText } from 'lucide-react'
import api from '../lib/api'
import type { Conversation, Message } from '../lib/types'

export default function Inbox() {
  const { id } = useParams<{ id?: string }>()
  const nav = useNavigate()
  const [convs, setConvs] = useState<Conversation[]>([])
  const [messages, setMessages] = useState<Message[]>([])
  const [body, setBody] = useState('')
  const [sending, setSending] = useState(false)
  const listRef = useRef<HTMLDivElement>(null)

  const activeId = id ? Number(id) : null
  const active = useMemo(() => convs.find((c) => c.id === activeId) ?? null, [convs, activeId])

  useEffect(() => {
    loadConvs()
    const iv = setInterval(loadConvs, 8000)
    return () => clearInterval(iv)
  }, [])

  useEffect(() => {
    if (activeId) loadMessages(activeId)
  }, [activeId])

  useEffect(() => {
    listRef.current?.scrollTo({ top: listRef.current.scrollHeight, behavior: 'smooth' })
  }, [messages])

  async function loadConvs() {
    const r = await api.get<Conversation[]>('/conversations')
    setConvs(r.data)
    if (!activeId && r.data.length > 0) nav(`/inbox/${r.data[0].id}`)
  }

  async function loadMessages(cid: number) {
    const r = await api.get<Message[]>(`/conversations/${cid}/messages`)
    setMessages(r.data)
  }

  async function send(e: FormEvent) {
    e.preventDefault()
    if (!active || !body.trim()) return
    setSending(true)
    try {
      const r = await api.post<Message>(`/conversations/${active.id}/messages`, { body })
      setMessages((m) => [...m, r.data])
      setBody('')
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro ao enviar')
    } finally {
      setSending(false)
    }
  }

  async function suggestReply() {
    if (!active) return
    try {
      const r = await api.post<{ text: string }>('/ai/copilot', { conversation_id: active.id, mode: 'reply' })
      setBody(r.data.text)
      toast.success('Sugestão gerada')
    } catch {
      toast.error('Erro no copiloto')
    }
  }

  async function summarize() {
    if (!active) return
    try {
      const r = await api.post<{ text: string }>('/ai/copilot', { conversation_id: active.id, mode: 'summarize' })
      toast(r.data.text, { duration: 10000, icon: '📝' })
    } catch {
      toast.error('Erro ao resumir')
    }
  }

  async function changeStatus(status: string) {
    if (!active) return
    await api.post(`/conversations/${active.id}/status/${status}`)
    loadConvs()
  }

  return (
    <div className="flex h-full">
      {/* List */}
      <div className="w-80 border-r border-slate-200 bg-white flex flex-col">
        <div className="px-5 py-4 border-b border-slate-200">
          <h1 className="font-semibold text-slate-900">Caixa de entrada</h1>
          <p className="text-xs text-slate-500">{convs.length} conversas</p>
        </div>
        <div className="overflow-y-auto flex-1">
          {convs.length === 0 && (
            <div className="p-6 text-sm text-slate-500 text-center">
              Nenhuma conversa ainda.
              <br />
              Crie um contato e abra conversa.
            </div>
          )}
          {convs.map((c) => (
            <button
              key={c.id}
              onClick={() => nav(`/inbox/${c.id}`)}
              className={`w-full text-left px-5 py-3 border-b border-slate-100 hover:bg-slate-50 ${
                activeId === c.id ? 'bg-brand-50' : ''
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="font-medium text-slate-900 truncate">{c.contact.name || c.contact.phone}</div>
                <span
                  className={`badge ${
                    c.status === 'open'
                      ? 'bg-green-100 text-green-700'
                      : c.status === 'bot'
                      ? 'bg-purple-100 text-purple-700'
                      : c.status === 'resolved'
                      ? 'bg-slate-100 text-slate-600'
                      : 'bg-yellow-100 text-yellow-700'
                  }`}
                >
                  {c.status}
                </span>
              </div>
              <div className="text-xs text-slate-500 mt-1">{c.contact.phone}</div>
            </button>
          ))}
        </div>
      </div>

      {/* Thread */}
      {active ? (
        <div className="flex-1 flex flex-col">
          <header className="px-6 py-4 border-b border-slate-200 bg-white flex items-center justify-between">
            <div>
              <div className="font-semibold text-slate-900">{active.contact.name || active.contact.phone}</div>
              <div className="text-xs text-slate-500">{active.contact.phone}</div>
            </div>
            <div className="flex gap-2">
              <button onClick={summarize} className="btn-secondary text-xs"><FileText size={14} /> Resumir</button>
              <select
                className="input py-1 text-sm"
                value={active.status}
                onChange={(e) => changeStatus(e.target.value)}
              >
                <option value="open">Aberta</option>
                <option value="pending">Pendente</option>
                <option value="resolved">Resolvida</option>
                <option value="bot">Bot</option>
              </select>
            </div>
          </header>

          <div ref={listRef} className="flex-1 overflow-y-auto p-6 bg-slate-50 space-y-3">
            {messages.map((m) => (
              <div
                key={m.id}
                className={`flex ${m.direction === 'outbound' ? 'justify-end' : 'justify-start'}`}
              >
                <div
                  className={`max-w-md px-4 py-2 rounded-2xl shadow-sm text-sm ${
                    m.direction === 'outbound'
                      ? m.sender === 'bot'
                        ? 'bg-purple-600 text-white'
                        : 'bg-brand-600 text-white'
                      : 'bg-white border border-slate-200'
                  }`}
                >
                  {m.sender === 'bot' && <div className="text-[10px] opacity-80 mb-0.5">🤖 Bot</div>}
                  <div className="whitespace-pre-wrap">{m.body}</div>
                  <div className="text-[10px] mt-1 opacity-70">
                    {new Date(m.created_at).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' })}
                  </div>
                </div>
              </div>
            ))}
          </div>

          <form onSubmit={send} className="p-4 bg-white border-t border-slate-200 flex gap-2">
            <button type="button" onClick={suggestReply} className="btn-secondary" title="Sugestão do Copiloto IA">
              <Sparkles size={16} />
            </button>
            <input
              className="input flex-1"
              placeholder="Digite sua mensagem…"
              value={body}
              onChange={(e) => setBody(e.target.value)}
            />
            <button type="submit" className="btn-primary" disabled={sending || !body.trim()}>
              <Send size={16} /> Enviar
            </button>
          </form>
        </div>
      ) : (
        <div className="flex-1 grid place-items-center text-slate-400">
          Selecione uma conversa
        </div>
      )}
    </div>
  )
}
