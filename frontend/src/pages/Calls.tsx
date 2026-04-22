import { useEffect, useState } from 'react'
import { Phone } from 'lucide-react'
import api from '../lib/api'
import type { Call } from '../lib/types'

export default function Calls() {
  const [calls, setCalls] = useState<Call[]>([])

  useEffect(() => {
    api.get<Call[]>('/calls').then((r) => setCalls(r.data))
  }, [])

  return (
    <div className="p-8 space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Ligações</h1>
        <p className="text-slate-500">Histórico de chamadas WhatsApp Business</p>
      </div>

      <div className="card overflow-hidden">
        <table className="w-full text-sm">
          <thead className="bg-slate-50 text-xs uppercase text-slate-500">
            <tr>
              <th className="text-left px-6 py-3">Contato</th>
              <th className="text-left px-6 py-3">Status</th>
              <th className="text-left px-6 py-3">Duração</th>
              <th className="text-left px-6 py-3">Início</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {calls.map((c) => (
              <tr key={c.id} className="hover:bg-slate-50">
                <td className="px-6 py-3 font-medium flex items-center gap-2"><Phone size={14} /> #{c.contact_id}</td>
                <td className="px-6 py-3">
                  <span className="badge bg-slate-100 text-slate-700">{c.status}</span>
                </td>
                <td className="px-6 py-3 text-slate-600">{c.duration_seconds}s</td>
                <td className="px-6 py-3 text-slate-600">{new Date(c.started_at).toLocaleString('pt-BR')}</td>
              </tr>
            ))}
            {calls.length === 0 && (
              <tr>
                <td colSpan={4} className="text-center text-slate-400 py-10">
                  Nenhuma ligação ainda. Inicie uma ligação pela página de Contatos.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>

      <div className="card p-6 bg-yellow-50 border-yellow-200">
        <div className="font-medium text-yellow-900">Meta Calling API</div>
        <p className="text-sm text-yellow-800 mt-1">
          Ligações reais dependem da liberação da Calling API na sua conta Meta WhatsApp Business.
          Enquanto não for liberada, o sistema registra ligações simuladas.
        </p>
      </div>
    </div>
  )
}
