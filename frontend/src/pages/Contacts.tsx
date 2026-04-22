import { FormEvent, useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { Plus, Search, Trash2, MessageSquare, Phone } from 'lucide-react'
import api from '../lib/api'
import type { Contact } from '../lib/types'

export default function Contacts() {
  const [contacts, setContacts] = useState<Contact[]>([])
  const [q, setQ] = useState('')
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ phone: '', name: '', email: '' })
  const nav = useNavigate()

  useEffect(() => {
    load()
  }, [])

  async function load() {
    const r = await api.get<Contact[]>('/contacts')
    setContacts(r.data)
  }

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    try {
      await api.post('/contacts', { ...form, tags: [], attributes: {} })
      toast.success('Contato criado')
      setShowModal(false)
      setForm({ phone: '', name: '', email: '' })
      load()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro')
    }
  }

  async function del(id: number) {
    if (!confirm('Excluir contato?')) return
    await api.delete(`/contacts/${id}`)
    load()
  }

  async function openConv(c: Contact) {
    const r = await api.post(`/conversations/${c.id}`)
    nav(`/inbox/${r.data.id}`)
  }

  async function call(c: Contact) {
    try {
      await api.post('/calls', { contact_id: c.id })
      toast.success('Ligação iniciada')
    } catch (e: any) {
      toast.error(e.response?.data?.detail || 'Erro')
    }
  }

  const filtered = contacts.filter(
    (c) => !q || c.name?.toLowerCase().includes(q.toLowerCase()) || c.phone.includes(q),
  )

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Contatos</h1>
          <p className="text-slate-500">{contacts.length} contatos</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Plus size={16} /> Novo contato
        </button>
      </div>

      <div className="card p-4">
        <div className="relative">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
          <input
            className="input pl-9"
            placeholder="Buscar por nome ou telefone…"
            value={q}
            onChange={(e) => setQ(e.target.value)}
          />
        </div>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="text-left px-6 py-3 font-medium">Nome</th>
              <th className="text-left px-6 py-3 font-medium">Telefone</th>
              <th className="text-left px-6 py-3 font-medium">E-mail</th>
              <th className="text-right px-6 py-3 font-medium">Ações</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100 text-sm">
            {filtered.map((c) => (
              <tr key={c.id} className="hover:bg-slate-50">
                <td className="px-6 py-3 font-medium text-slate-900">{c.name || '—'}</td>
                <td className="px-6 py-3 text-slate-600">{c.phone}</td>
                <td className="px-6 py-3 text-slate-600">{c.email || '—'}</td>
                <td className="px-6 py-3 text-right space-x-1">
                  <button onClick={() => openConv(c)} className="btn-secondary text-xs" title="Abrir conversa"><MessageSquare size={14} /></button>
                  <button onClick={() => call(c)} className="btn-secondary text-xs" title="Ligar"><Phone size={14} /></button>
                  <button onClick={() => del(c.id)} className="btn-secondary text-xs text-red-600" title="Excluir"><Trash2 size={14} /></button>
                </td>
              </tr>
            ))}
            {filtered.length === 0 && (
              <tr>
                <td colSpan={4} className="text-center text-slate-400 py-10">Nenhum contato</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 grid place-items-center p-4 z-50">
          <form onSubmit={onSubmit} className="card w-full max-w-md p-6 space-y-4">
            <h2 className="text-lg font-semibold">Novo contato</h2>
            <div>
              <label className="label">Telefone (com DDI, ex: 5511999999999)</label>
              <input required className="input" value={form.phone} onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))} />
            </div>
            <div>
              <label className="label">Nome</label>
              <input className="input" value={form.name} onChange={(e) => setForm((f) => ({ ...f, name: e.target.value }))} />
            </div>
            <div>
              <label className="label">E-mail</label>
              <input type="email" className="input" value={form.email} onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))} />
            </div>
            <div className="flex justify-end gap-2 pt-2">
              <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
              <button type="submit" className="btn-primary">Criar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
