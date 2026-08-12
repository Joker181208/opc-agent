export interface ChatMessage {
  id: string
  sessionId: string
  agentRole: string
  messageType: 'user' | 'assistant' | 'system'
  content: string
  metadata?: Record<string, any>
  createdAt: string
}

export interface ChatSession {
  sessionId: string
  agentRole: string
  lastMessage: string
  lastUpdated: string
}

export interface ContentHistory {
  id: string
  platform: string
  contentType: string
  inputPrompt?: string
  outputContent: string
  variants: string[]
  rating?: number
  createdAt: string
}

export interface AdsData {
  id: string
  platform: string
  dataDate: string
  planName?: string
  spend: number
  impressions: number
  clicks: number
  conversions: number
  ctr: number
  cpc: number
  cpm: number
  roi: number
  rawData: Record<string, any>
}

export interface ReportHistory {
  id: string
  reportType: string
  startDate: string
  endDate: string
  markdownContent?: string
  filePath?: string
  createdAt: string
}

export interface AgentConfig {
  id: string
  name: string
  description: string
  systemPrompt?: string
  model?: string
}

export interface ApiResponse<T = any> {
  success: boolean
  data?: T
  message?: string
}
