import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import toast from 'react-hot-toast'
import { ArrowLeft, Plus, Save, Trash2 } from 'lucide-react'
import api from '../lib/api'
import type { Chatbot, ChatbotFlow } from '../lib/types'

type Node = { id: string; type: string; text?: string; save_as?: string; system_prompt?: string }

const nodeTypes = [
  { value: 'message', label: 'Mensagem' },
  { value: 'question', label: 'Pergunta (salva resposta)' },
  { value: 'ai_agent', label: 'Agente de IA' },
  { value: 'end', label: 'Fim' },
]

export default function ChatbotEditor() {
  const { id } = useParams<{ id: string }>()
  const nav = useNavigate()
  const [bot, setBot] = useState<Chatbot | null>(null)
  const [flow, setFlow] = useState<ChatbotFlow>({ nodes: [], edges: [] })
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    api.get<Chatbot>(`/chatbots/${id}`).then((r) => {
      setBot(r.data)
      const f = r.data.flow && r.data.flow.nodes ? r.data.flow : { nodes: [], edges: [] }
      setFlow(f)
    })
  }, [id])

  function addNode() {
    const newId = `n${Date.now()}`
    const newNode: Node = { id: newId, type: 'message', text: '' }
    const lastNode = flow.nodes[flow.nodes.length - 1]
    setFlow({
      nodes: [...flow.nodes, newNode as any],
      edges: lastNode ? [...flow.edges, { from: lastNode.id, to: newId }] : flow.edges,
    })
  }

  function updateNode(idx: number, patch: Partial<Node>) {
    const nodes = [...flow.nodes]
    nodes[idx] = { ...(nodes[idx] as any), ...patch } as any
    setFlow({ ...flow, nodes })
  }

  function removeNode(idx: number) {
    const nid = flow.nodes[idx].id
    setFlow({
      nodes: flow.nodes.filter((_, i) => i !== idx),
      edges: flow.edges.filter((e) => e.from !== nid && e.to !== nid),
    })
  }

  async function save() {
    if (!bot) return
    setSaving(true)
    try {
      await api.put(`/chatbots/${bot.id}`, { ...bot, flow })
      toast.success('Fluxo salvo')
    } catch (e: any) {
      toast.error('Erro ao salvar')
    } finally {
      setSaving(false)
    }
  }

  if (!bot) return <div className="p-8">Carregando…</div>

  return (
    <div className="p-8 space-y-6 max-w-5xl">
      <div className="flex items-center gap-3">
        <button onClick={() => nav('/chatbots')} className="btn-secondary"><ArrowLeft size={16} /></button>
        <div className="flex-1">
          <h1 className="text-2xl font-bold text-slate-900">{bot.name}</h1>
          <p className="text-slate-500">Editor de fluxo sem código</p>
        </div>
        <button onClick={save} className="btn-primary" disabled={saving}>
          <Save size={16} /> {saving ? 'Salvando…' : 'Salvar fluxo'}
        </button>
      </div>

      <div className="card p-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="label">Nome</label>
            <input className="input" value={bot.name} onChange={(e) => setBot({ ...bot, name: e.target.value })} />
          </div>
          <div>
            <label className="label">Palavra-chave de gatilho</label>
            <input className="input" value={bot.trigger_keyword ?? ''} onChange={(e) => setBot({ ...bot, trigger_keyword: e.target.value })} placeholder="ex: oi, começar" />
          </div>
          <div>
            <label className="label">Descrição</label>
            <input className="input" value={bot.description ?? ''} onChange={(e) => setBot({ ...bot, description: e.target.value })} />
          </div>
        </div>
      </div>

      <div className="card p-6">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-slate-900">Nós do fluxo</h2>
          <button onClick={addNode} className="btn-secondary"><Plus size={14} /> Adicionar nó</button>
        </div>

        <div className="space-y-3">
          {flow.nodes.map((n, idx) => {
            const node = n as any as Node
            return (
              <div key={node.id} className="border border-slate-200 rounded-lg p-4 bg-slate-50">
                <div className="flex items-center gap-3">
                  <span className="text-xs font-mono bg-slate-200 px-2 py-1 rounded">#{idx + 1}</span>
                  <span className="text-xs font-mono text-slate-500">{node.id}</span>
                  <select
                    className="input py-1 text-sm max-w-xs"
                    value={node.type}
                    onChange={(e) => updateNode(idx, { type: e.target.value })}
                    disabled={node.type === 'start'}
                  >
                    {node.type === 'start' && <option value="start">Início</option>}
                    {nodeTypes.map((t) => (
                      <option key={t.value} value={t.value}>{t.label}</option>
                    ))}
                  </select>
                  <div className="flex-1" />
                  {node.type !== 'start' && (
                    <button onClick={() => removeNode(idx)} className="p-2 text-red-600 hover:bg-red-50 rounded"><Trash2 size={14} /></button>
                  )}
                </div>

                {(node.type === 'message' || node.type === 'question') && (
                  <div className="mt-3">
                    <label className="label">Texto enviado ao contato</label>
                    <textarea
                      className="input"
                      rows={2}
                      value={node.text ?? ''}
                      onChange={(e) => updateNode(idx, { text: e.target.value })}
                      placeholder="Pode usar variáveis como {{name}}"
                    />
                  </div>
                )}

                {node.type === 'question' && (
                  <div className="mt-3">
                    <label className="label">Salvar resposta em</label>
                    <input
                      className="input"
                      value={node.save_as ?? 'answer'}
                      onChange={(e) => updateNode(idx, { save_as: e.target.value })}
                    />
                  </div>
                )}

                {node.type === 'ai_agent' && (
                  <div className="mt-3">
                    <label className="label">System prompt (personalidade do agente)</label>
                    <textarea
                      className="input"
                      rows={3}
                      value={node.system_prompt ?? ''}
                      onChange={(e) => updateNode(idx, { system_prompt: e.target.value })}
                      placeholder="Você é um atendente especialista em..."
                    />
                  </div>
                )}
              </div>
            )
          })}
          {flow.nodes.length === 0 && (
            <div className="text-center py-10 text-slate-500">
              Fluxo vazio. Clique em “Adicionar nó”.
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
