import { FormEvent, useEffect, useState } from 'react'
import toast from 'react-hot-toast'
import { Plus, BookOpen, Trash2 } from 'lucide-react'
import api from '../lib/api'
import type { KnowledgeDoc } from '../lib/types'

export default function Knowledge() {
  const [docs, setDocs] = useState<KnowledgeDoc[]>([])
  const [showModal, setShowModal] = useState(false)
  const [form, setForm] = useState({ title: '', content: '' })

  useEffect(() => {
    load()
  }, [])

  async function load() {
    const r = await api.get<KnowledgeDoc[]>('/knowledge')
    setDocs(r.data)
  }

  async function submit(e: FormEvent) {
    e.preventDefault()
    await api.post('/knowledge', form)
    toast.success('Documento adicionado')
    setShowModal(false)
    setForm({ title: '', content: '' })
    load()
  }

  async function del(id: number) {
    if (!confirm('Excluir documento?')) return
    await api.delete(`/knowledge/${id}`)
    load()
  }

  return (
    <div className="p-8 space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">Base de Conhecimento</h1>
          <p className="text-slate-500">Documentos usados pelo agente de IA para responder</p>
        </div>
        <button onClick={() => setShowModal(true)} className="btn-primary">
          <Plus size={16} /> Adicionar documento
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {docs.map((d) => (
          <div key={d.id} className="card p-5">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-indigo-50 text-indigo-600 grid place-items-center"><BookOpen size={18} /></div>
                <h3 className="font-semibold text-slate-900">{d.title}</h3>
              </div>
              <button onClick={() => del(d.id)} className="p-2 text-slate-400 hover:text-red-600"><Trash2 size={14} /></button>
            </div>
            <p className="text-sm text-slate-600 mt-3 line-clamp-4 whitespace-pre-wrap">{d.content}</p>
          </div>
        ))}
        {docs.length === 0 && (
          <div className="col-span-full card p-10 text-center text-slate-500">
            Adicione FAQs, políticas e manuais que o agente de IA deve usar ao responder.
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 grid place-items-center p-4 z-50">
          <form onSubmit={submit} className="card w-full max-w-lg p-6 space-y-4">
            <h2 className="text-lg font-semibold">Novo documento</h2>
            <div>
              <label className="label">Título</label>
              <input required className="input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
            </div>
            <div>
              <label className="label">Conteúdo</label>
              <textarea required rows={8} className="input" value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} placeholder="Cole aqui o texto da FAQ, manual, política..." />
            </div>
            <div className="flex justify-end gap-2">
              <button type="button" onClick={() => setShowModal(false)} className="btn-secondary">Cancelar</button>
              <button type="submit" className="btn-primary">Salvar</button>
            </div>
          </form>
        </div>
      )}
    </div>
  )
}
