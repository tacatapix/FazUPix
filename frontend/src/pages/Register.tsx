import { FormEvent, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { useAuth } from '../contexts/AuthContext'

export default function Register() {
  const { register } = useAuth()
  const nav = useNavigate()
  const [form, setForm] = useState({ name: '', workspace_name: '', email: '', password: '' })
  const [loading, setLoading] = useState(false)

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    setLoading(true)
    try {
      await register(form)
      toast.success('Conta criada!')
      nav('/')
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Erro ao criar conta')
    } finally {
      setLoading(false)
    }
  }

  function set<K extends keyof typeof form>(k: K, v: string) {
    setForm((f) => ({ ...f, [k]: v }))
  }

  return (
    <div className="min-h-screen grid place-items-center bg-gradient-to-br from-brand-50 to-white p-4">
      <div className="card w-full max-w-md p-8">
        <div className="flex items-center gap-3 mb-6">
          <div className="w-11 h-11 rounded-xl bg-brand-600 flex items-center justify-center text-white font-bold text-lg">W</div>
          <div>
            <h1 className="text-xl font-bold text-slate-900">Criar conta</h1>
            <p className="text-sm text-slate-500">Grátis · dispensa cartão</p>
          </div>
        </div>
        <form onSubmit={onSubmit} className="space-y-4">
          <div>
            <label className="label">Nome completo</label>
            <input required className="input" value={form.name} onChange={(e) => set('name', e.target.value)} placeholder="Seu nome" />
          </div>
          <div>
            <label className="label">Nome da empresa / workspace</label>
            <input required className="input" value={form.workspace_name} onChange={(e) => set('workspace_name', e.target.value)} placeholder="Minha Empresa" />
          </div>
          <div>
            <label className="label">E-mail</label>
            <input required type="email" className="input" value={form.email} onChange={(e) => set('email', e.target.value)} placeholder="voce@empresa.com" />
          </div>
          <div>
            <label className="label">Senha</label>
            <input required type="password" minLength={6} className="input" value={form.password} onChange={(e) => set('password', e.target.value)} placeholder="mínimo 6 caracteres" />
          </div>
          <button type="submit" className="btn-primary w-full" disabled={loading}>
            {loading ? 'Criando…' : 'Criar conta'}
          </button>
        </form>
        <p className="text-sm text-slate-500 text-center mt-6">
          Já tem conta?{' '}
          <Link to="/login" className="text-brand-700 font-medium hover:underline">
            Entrar
          </Link>
        </p>
      </div>
    </div>
  )
}
