import { FormEvent, useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Plus, Megaphone, Copy, Trash2, ExternalLink } from 'lucide-react'
import api from '../lib/api'
import type { Campaign } from '../lib/types'

export default function Campaigns() {
  const [items, setItems] = useState<Campaign[]>([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({
    name: '',
    channel: 'click_to_whatsapp',
    prefilled_message: '',
    target_phone: '',
  })

  useEffect(() => {
    load()
  }, [])

  async function load() {
    const r = await api.get<Campaign[]>('/campaigns')
    setItems(r.data)
  }

  async function submit(e: FormEvent) {
    e.preventDefault()
    await api.post('/campaigns', { ...form, utm: {} })
    toast.success('Campanha criada')
    setShowModal(false)
    setForm({ name: '', channel: 'click_to_whatsapp', prefilled_message: '', target_phone: '' })
    load()
  }

  async function del(id: number) {
    if (!confirm('Excluir campanha?')) return
    await api.delete(`/campaigns/${id}`)
    load()
  }

  function trackUrl(code: string) {
    return `${window.location.origin}/c/${code}`
  }

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Campanhas</h1>
          <p className="text-slate-500">Anúncios Click-to-WhatsApp com rastreio</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Plus size={16} /> Nova campanha
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {items.map((c) => (
          <div key={c.id} className="card p-5">
            <div className="flex items-start justify-between">
              <div className="w-11 h-11 rounded-lg bg-pink-50 text-pink-600 flex items-center justify-center">
                <Megaphone size={20} />
              </div>
              <button onClick={() => del(c.id)} className="p-2 text-slate-400 hover:text-red-600"><Trash2 size={14} /></button>
            </div>
            <h3 className="font-semibold text-slate-900 mt-4">{c.name}</h3>
            <div className="mt-2 text-sm text-slate-500">Destino: +{c.target_phone || '—'}</div>
            <div className="mt-4 flex items-center gap-2 bg-slate-50 rounded-lg px-3 py-2 text-xs">
              <code className="flex-1 truncate">{trackUrl(c.short_code)}</code>
              <button
                onClick={() => {
                  navigator.clipboard.writeText(trackUrl(c.short_code))
                  toast.success('Copiado')
                }}
                className="p-1 text-slate-500 hover:text-slate-900"
              ><Copy size={14} /></button>
              <a href={trackUrl(c.short_code)} target="_blank" rel="noreferrer" className="p-1 text-slate-500 hover:text-slate-900">
                <ExternalLink size={14} />
              </a>
            </div>
            <div className="mt-4 grid grid-cols-3 text-center text-xs">
              <div>
                <div className="text-lg font-semibold text-slate-900">{c.stats.clicks ?? 0}</div>
                <div className="text-slate-500">cliques</div>
              </div>
              <div>
                <div className="text-lg font-semibold text-slate-900">{c.stats.conversations_started ?? 0}</div>
                <div className="text-slate-500">conversas</div>
              </div>
              <div>
                <div className="text-lg font-semibold text-slate-900">{c.sent_count}</div>
                <div className="text-slate-500">disparos</div>
              </div>
            </div>
          </div>
        ))}
        {items.length === 0 && (
          <div className="col-span-full card p-10 text-center text-slate-500">
            Crie sua primeira campanha para gerar links rastreáveis.
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 grid place-items-center p-4 z-50">
          <form onSubmit={submit} className="card w-full max-w-md p-6 space-y-4">
            <h2 className="text-lg font-semibold">Nova campanha</h2>
            <div>
              <label className="label">Nome</label>
              <input required className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div>
              <label className="label">Telefone WhatsApp destino (ex: 5511999999999)</label>
              <input required className="input" value={form.target_phone} onChange={(e) => setForm({ ...form, target_phone: e.target.value })} />
            </div>
            <div>
              <label className="label">Mensagem pré-preenchida</label>
              <textarea className="input" rows={3} value={form.prefilled_message} onChange={(e) => setForm({ ...form, prefilled_message: e.target.value })} placeholder="Olá! Vim pelo anúncio…" />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
              <button type="submit" className="btn-primary">Criar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
