import { NavLink, Outlet } from 'react-router-dom'
import {
  LayoutDashboard,
  Inbox,
  Users,
  Bot,
  Megaphone,
  Phone,
  BookOpen,
  UserCog,
  Settings,
  LogOut,
} from 'lucide-react'
import { useAuth } from '../contexts/AuthContext'
import clsx from 'clsx'

const nav = [
  { to: '/', icon: LayoutDashboard, label: 'Dashboard', end: true },
  { to: '/inbox', icon: Inbox, label: 'Caixa de entrada' },
  { to: '/contacts', icon: Users, label: 'Contatos' },
  { to: '/chatbots', icon: Bot, label: 'Chatbots' },
  { to: '/campaigns', icon: Megaphone, label: 'Campanhas' },
  { to: '/calls', icon: Phone, label: 'Ligações' },
  { to: '/knowledge', icon: BookOpen, label: 'Base de Conhecimento' },
  { to: '/team', icon: UserCog, label: 'Equipe' },
  { to: '/settings', icon: Settings, label: 'Configurações' },
]

export default function Layout() {
  const { user, logout } = useAuth()
  return (
    <div className="h-full flex">
      <aside className="w-64 bg-white border-r border-slate-200 flex flex-col">
        <div className="px-6 py-5 border-b border-slate-200">
          <div className="flex items-center gap-2">
            <div className="w-9 h-9 rounded-xl bg-brand-600 flex items-center justify-center text-white font-bold">W</div>
            <div>
              <div className="font-semibold text-slate-900">WhatsAuto</div>
              <div className="text-xs text-slate-500">Painel de automação</div>
            </div>
          </div>
        </div>
        <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
          {nav.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              end={item.end}
              className={({ isActive }) => clsx('nav-item', isActive && 'nav-item-active')}
            >
              <item.icon size={18} />
              {item.label}
            </NavLink>
          ))}
        </nav>
        <div className="p-3 border-t border-slate-200">
          <div className="flex items-center gap-3 px-2 py-2">
            <div className="w-9 h-9 rounded-full bg-slate-200 flex items-center justify-center font-semibold text-slate-700">
              {user?.name?.[0]?.toUpperCase() ?? 'U'}
            </div>
            <div className="flex-1 min-w-0">
              <div className="text-sm font-medium text-slate-900 truncate">{user?.name}</div>
              <div className="text-xs text-slate-500 truncate">{user?.email}</div>
            </div>
            <button onClick={logout} className="p-2 rounded-lg hover:bg-slate-100 text-slate-500" title="Sair">
              <LogOut size={16} />
            </button>
          </div>
        </div>
      </aside>
      <main className="flex-1 overflow-auto bg-slate-50">
        <Outlet />
      </main>
    </div>
  )
}
