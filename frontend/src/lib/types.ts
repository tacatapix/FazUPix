export type User = {
  id: number
  email: string
  name: string
  role: string
  workspace_id: number
}

export type Contact = {
  id: number
  phone: string
  name: string | null
  email: string | null
  tags: string[]
  attributes: Record<string, unknown>
  created_at: string
}

export type Message = {
  id: number
  direction: 'inbound' | 'outbound'
  body: string
  media_url: string | null
  status: string
  sender: string
  created_at: string
}

export type Conversation = {
  id: number
  contact_id: number
  status: 'open' | 'pending' | 'resolved' | 'bot'
  subject: string | null
  assigned_agent_id: number | null
  last_message_at: string
  created_at: string
  contact: Contact
  unread_count: number
}

export type ChatbotFlow = {
  nodes: Array<Record<string, unknown> & { id: string; type: string }>
  edges: Array<{ from: string; to: string; condition?: Record<string, unknown> }>
}

export type Chatbot = {
  id: number
  name: string
  description: string | null
  trigger_keyword: string | null
  is_active: boolean
  is_default: boolean
  flow: ChatbotFlow
  created_at: string
  updated_at: string
}

export type Campaign = {
  id: number
  name: string
  channel: string
  prefilled_message: string
  template_name: string | null
  target_phone: string | null
  utm: Record<string, unknown>
  stats: { clicks?: number; conversations_started?: number; sent?: number; delivered?: number }
  short_code: string
  sent_count: number
  created_at: string
}

export type KnowledgeDoc = {
  id: number
  title: string
  content: string
  created_at: string
}

export type Call = {
  id: number
  contact_id: number
  status: string
  duration_seconds: number
  started_at: string
  ended_at: string | null
}

export type TeamMember = {
  id: number
  email: string
  name: string
  role: string
}

export type DashboardStats = {
  contacts: number
  conversations_open: number
  conversations_resolved: number
  messages_today: number
  chatbots_active: number
  campaigns: number
  calls_today: number
}
