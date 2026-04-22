import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { useAuth } from './contexts/AuthContext'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import Inbox from './pages/Inbox'
import Contacts from './pages/Contacts'
import Chatbots from './pages/Chatbots'
import ChatbotEditor from './pages/ChatbotEditor'
import Campaigns from './pages/Campaigns'
import Calls from './pages/Calls'
import Knowledge from './pages/Knowledge'
import Team from './pages/Team'
import Settings from './pages/Settings'

function Protected({ children }: { children: JSX.Element }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="flex items-center justify-center h-screen">Carregando…</div>
  if (!user) return <Navigate to="/login" replace />
  return children
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route
        path="/"
        element={
          <Protected>
            <Layout />
          </Protected>
        }
      >
        <Route index element={<Dashboard />} />
        <Route path="inbox" element={<Inbox />} />
        <Route path="inbox/:id" element={<Inbox />} />
        <Route path="contacts" element={<Contacts />} />
        <Route path="chatbots" element={<Chatbots />} />
        <Route path="chatbots/:id" element={<ChatbotEditor />} />
        <Route path="campaigns" element={<Campaigns />} />
        <Route path="calls" element={<Calls />} />
        <Route path="knowledge" element={<Knowledge />} />
        <Route path="team" element={<Team />} />
        <Route path="settings" element={<Settings />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
