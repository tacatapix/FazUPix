import { FormEvent, useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Plus, Trash2 } from 'lucide-react'
import api from '../lib/api'
import type { TeamMember } from '../lib/types'
import { useAuth } from '../contexts/AuthContext'

export default function Team() {
  const { user } = useAuth()
  const [members, setMembers] = useState<TeamMember[]>([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ email: '', name: '', password: '', role: 'agent' })

  useEffect(() => {
    load()
  }, [])

  async function load() {
    const r = await api.get<TeamMember[]>('/team')
    setMembers(r.data)
  }

  async function submit(e: FormEvent) {
    e.preventDefault()
    try {
      await api.post('/team', form)
      toast.success('Membro adicionado')
      setShowModal(false)
      setForm({ email: '', name: '', password: '', role: 'agent' })
      load()
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro')
    }
  }

  async function del(id: number) {
    if (!confirm('Remover membro?')) return
    await api.delete(`/team/${id}`)
    load()
  }

  const isAdmin = user?.role === 'owner' || user?.role === 'admin'

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Equipe</h1>
          <p className="text-slate-500">Gerencie os agentes do workspace</p>
        </div>
        {isAdmin && (
          <button onClick={() => setShowModal(true)} className="btn-primary">
            <Plus size={16} /> Adicionar membro
          </button>
        )}
      </div>

      <div className="card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="text-left px-6 py-3">Nome</th>
              <th className="text-left px-6 py-3">E-mail</th>
              <th className="text-left px-6 py-3">Papel</th>
              <th className="text-right px-6 py-3">Ações</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {members.map((m) => (
              <tr key={m.id} className="hover:bg-slate-50">
                <td className="px-6 py-3 font-medium">{m.name}</td>
                <td className="px-6 py-3 text-slate-600">{m.email}</td>
                <td className="px-6 py-3"><span className="badge bg-slate-100 text-slate-700">{m.role}</span></td>
                <td className="px-6 py-3 text-right">
                  {isAdmin && m.id !== user?.id && (
                    <button onClick={() => del(m.id)} className="btn-secondary text-xs text-red-600"><Trash2 size={14} /></button>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 grid place-items-center p-4 z-50">
          <form onSubmit={submit} className="card w-full max-w-md p-6 space-y-4">
            <h2 className="text-lg font-semibold">Novo membro</h2>
            <div>
              <label className="label">Nome</label>
              <input required className="input" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })} />
            </div>
            <div>
              <label className="label">E-mail</label>
              <input required type="email" className="input" value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} />
            </div>
            <div>
              <label className="label">Senha temporária</label>
              <input required minLength={6} type="password" className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} />
            </div>
            <div>
              <label className="label">Papel</label>
              <select className="input" value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
                <option value="agent">Agente</option>
                <option value="admin">Admin</option>
              </select>
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
              <button type="submit" className="btn-primary">Adicionar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
