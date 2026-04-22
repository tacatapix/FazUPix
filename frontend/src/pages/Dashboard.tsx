import { useEffect, useState } from 'react'
import { MessageSquare, Users, Bot, Megaphone, Phone, CheckCircle2, Activity } from 'lucide-react'
import api from '../lib/api'
import type { DashboardStats } from '../lib/types'

const cards = [
  { key: 'contacts' as const, label: 'Contatos', icon: Users, color: 'text-blue-600 bg-blue-50' },
  { key: 'conversations_open' as const, label: 'Conversas abertas', icon: MessageSquare, color: 'text-green-600 bg-green-50' },
  { key: 'conversations_resolved' as const, label: 'Resolvidas', icon: CheckCircle2, color: 'text-emerald-600 bg-emerald-50' },
  { key: 'messages_today' as const, label: 'Mensagens nas últimas 24h', icon: Activity, color: 'text-purple-600 bg-purple-50' },
  { key: 'chatbots_active' as const, label: 'Chatbots ativos', icon: Bot, color: 'text-orange-600 bg-orange-50' },
  { key: 'campaigns' as const, label: 'Campanhas', icon: Megaphone, color: 'text-pink-600 bg-pink-50' },
  { key: 'calls_today' as const, label: 'Ligações hoje', icon: Phone, color: 'text-cyan-600 bg-cyan-50' },
]

export default function Dashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)

  useEffect(() => {
    api.get<DashboardStats>('/dashboard/stats').then((r) => setStats(r.data))
  }, [])

  return (
    <div className="p-8 space-y-8">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Dashboard</h1>
        <p className="text-slate-500">Visão geral da sua operação WhatsApp</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {cards.map((c) => (
          <div key={c.key} className="card p-5">
            <div className={`w-11 h-11 rounded-lg flex items-center justify-center ${c.color}`}>
              <c.icon size={22} />
            </div>
            <div className="text-3xl font-bold text-slate-900 mt-4">{stats?.[c.key] ?? '—'}</div>
            <div className="text-sm text-slate-500">{c.label}</div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card p-6">
          <h2 className="font-semibold text-slate-900 mb-2">Começar agora</h2>
          <ol className="space-y-3 text-sm text-slate-600 list-decimal list-inside">
            <li>Configure seu token WhatsApp em <span className="font-medium">Configurações</span></li>
            <li>Crie um chatbot sem código em <span className="font-medium">Chatbots</span></li>
            <li>Adicione documentos em <span className="font-medium">Base de Conhecimento</span> para o agente de IA</li>
            <li>Crie uma campanha click-to-WhatsApp em <span className="font-medium">Campanhas</span></li>
            <li>Convide sua equipe em <span className="font-medium">Equipe</span></li>
          </ol>
        </div>
        <div className="card p-6">
          <h2 className="font-semibold text-slate-900 mb-2">Recursos disponíveis</h2>
          <ul className="space-y-2 text-sm text-slate-600">
            <li>✓ Chatbot sem código (builder visual)</li>
            <li>✓ Agente de suporte com IA (OpenAI)</li>
            <li>✓ Anúncios Click-to-WhatsApp com rastreio</li>
            <li>✓ Caixa de entrada da equipe em tempo real</li>
            <li>✓ Ligações WhatsApp Business (Meta Calling API)</li>
            <li>✓ Wati AI Copilot (sugestões e resumos)</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
