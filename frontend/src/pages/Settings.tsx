import { useAuth } from '../contexts/AuthContext'

export default function Settings() {
  const { user } = useAuth()

  return (
    <div className="p-8 space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-slate-900">Configurações</h1>
        <p className="text-slate-500">Integrações e preferências do workspace</p>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold text-slate-900">Conta</h2>
        <dl className="mt-4 grid grid-cols-2 gap-y-3 text-sm">
          <dt className="text-slate-500">Nome</dt>
          <dd className="font-medium">{user?.name}</dd>
          <dt className="text-slate-500">E-mail</dt>
          <dd className="font-medium">{user?.email}</dd>
          <dt className="text-slate-500">Papel</dt>
          <dd className="font-medium">{user?.role}</dd>
          <dt className="text-slate-500">Workspace ID</dt>
          <dd className="font-medium">#{user?.workspace_id}</dd>
        </dl>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold text-slate-900">Integração WhatsApp Cloud API</h2>
        <p className="text-sm text-slate-500 mt-1">
          As credenciais são lidas do arquivo <code className="bg-slate-100 px-1 rounded">backend/.env</code>.
          Para produção, rotacione o token Meta periodicamente.
        </p>
        <ol className="mt-4 text-sm text-slate-700 space-y-2 list-decimal list-inside">
          <li>No Meta for Developers, crie um app do tipo Business e adicione o produto WhatsApp.</li>
          <li>Gere um <strong>token permanente</strong> via Business Settings → System Users.</li>
          <li>Anote o <strong>Phone Number ID</strong> em API Setup.</li>
          <li>Configure o webhook apontando para <code className="bg-slate-100 px-1 rounded">/api/webhooks/whatsapp</code>.</li>
          <li>Inscreva-se no campo <strong>messages</strong>.</li>
        </ol>
      </div>

      <div className="card p-6">
        <h2 className="font-semibold text-slate-900">OpenAI</h2>
        <p className="text-sm text-slate-500 mt-1">
          Configure <code className="bg-slate-100 px-1 rounded">OPENAI_API_KEY</code> no backend para
          habilitar o agente de IA e o Wati AI Copilot. Sem a chave, o agente usa respostas por regras
          (modo offline).
        </p>
      </div>
    </div>
  )
}
