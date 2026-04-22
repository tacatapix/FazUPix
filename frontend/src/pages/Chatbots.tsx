import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Bot, Trash2 } from 'lucide-react'
import toast from 'react-hot-toast'
import api from '../lib/api'
import type { Chatbot } from '../lib/types'

export default function Chatbots() {
  const [bots, setBots] = useState<Chatbot[]>([])

  useEffect(() => {
    load()
  }, [])

  async function load() {
    const r = await api.get<Chatbot[]>('/chatbots')
    setBots(r.data)
  }

  async function create() {
    const name = prompt('Nome do chatbot:')
    if (!name) return
    const r = await api.post<Chatbot>('/chatbots', {
      name,
      description: '',
      trigger_keyword: '',
      is_active: true,
      is_default: false,
      flow: {},
    })
    toast.success('Chatbot criado (template padrão carregado)')
    setBots((b) => [r.data, ...b])
  }

  async function toggle(b: Chatbot) {
    await api.put(`/chatbots/${b.id}`, { ...b, is_active: !b.is_active })
    load()
  }

  async function setDefault(b: Chatbot) {
    for (const x of bots) {
      if (x.is_default && x.id !== b.id) {
        await api.put(`/chatbots/${x.id}`, { ...x, is_default: false })
      }
    }
    await api.put(`/chatbots/${b.id}`, { ...b, is_default: true })
    toast.success('Definido como padrão')
    load()
  }

  async function del(id: number) {
    if (!confirm('Excluir chatbot?')) return
    await api.delete(`/chatbots/${id}`)
    load()
  }

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Chatbots</h1>
          <p className="text-slate-500">Construa fluxos sem código</p>
        </div>
        <button onClick={create} className="btn-primary">
          <Plus size={16} /> Novo chatbot
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {bots.map((b) => (
          <div key={b.id} className="card p-5">
            <div className="flex items-start justify-between">
              <div className="w-11 h-11 rounded-lg bg-brand-50 text-brand-700 flex items-center justify-center">
                <Bot size={20} />
              </div>
              <div className="flex gap-1">
                <label className="flex items-center gap-1 text-xs text-slate-600">
                  <input type="checkbox" checked={b.is_active} onChange={() => toggle(b)} /> ativo
                </label>
              </div>
            </div>
            <h3 className="font-semibold text-slate-900 mt-4">{b.name}</h3>
            <p className="text-sm text-slate-500 line-clamp-2 mt-1">{b.description || 'Sem descrição'}</p>
            {b.is_default && <span className="badge bg-brand-100 text-brand-700 mt-2">Padrão</span>}
            <div className="mt-5 flex gap-2">
              <Link to={`/chatbots/${b.id}`} className="btn-secondary flex-1 text-center">Editar fluxo</Link>
              {!b.is_default && (
                <button onClick={() => setDefault(b)} className="btn-secondary text-xs">Definir padrão</button>
              )}
              <button onClick={() => del(b.id)} className="btn-secondary text-xs text-red-600"><Trash2 size={14} /></button>
            </div>
          </div>
        ))}
        {bots.length === 0 && (
          <div className="col-span-full card p-10 text-center text-slate-500">
            Crie seu primeiro chatbot. O template padrão já vem pronto para editar.
          </div>
        )}
      </div>
    </div>
  )
}
