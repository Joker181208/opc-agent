import React, { useState, useRef, useEffect } from 'react'
import { Send, Loader2, BookOpen } from 'lucide-react'

interface Message {
  type: 'user' | 'assistant'
  content: string
}

interface Agent {
  id: string
  name: string
  description: string
  model: string
  tools: string[]
}

export const ChatPage: React.FC = () => {
  const [message, setMessage] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [isLoading, setIsLoading] = useState(false)
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [agents, setAgents] = useState<Agent[]>([])
  const [selectedAgent, setSelectedAgent] = useState('content-creator')
  const [useKnowledge, setUseKnowledge] = useState(false)
  const wsRef = useRef<WebSocket | null>(null)
  const messagesEndRef = useRef<HTMLDivElement | null>(null)

  // 加载 Agent 列表
  useEffect(() => {
    fetch('/api/v1/chat/agents')
      .then(res => res.json())
      .then(data => {
        if (data.success && data.data.length > 0) {
          setAgents(data.data)
        }
      })
      .catch(e => console.error('加载 agents 失败', e))
  }, [])

  // 自动滚动到底部
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, isLoading])

  const handleSend = async () => {
    if (!message.trim() || isLoading) return

    const userMessage = message
    setMessage('')
    setIsLoading(true)

    // 先把用户消息上屏
    setMessages(prev => [...prev, { type: 'user', content: userMessage }])

    // 预占一个空的助手消息位，流式追加内容
    setMessages(prev => [...prev, { type: 'assistant', content: '' }])

    try {
      // 复用已有 WebSocket 连接，否则新建
      let ws = wsRef.current
      if (!ws || ws.readyState !== WebSocket.OPEN) {
        const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
        ws = new WebSocket(`${protocol}//${window.location.host}/ws/chat`)
        wsRef.current = ws
      }

      await new Promise<void>((resolve, reject) => {
        const onOpen = () => {
          ws!.send(JSON.stringify({
            type: 'message',
            sessionId: sessionId || undefined,
            message: userMessage,
            agentRole: selectedAgent,
            useKnowledge: useKnowledge,
          }))
          resolve()
        }
        if (ws!.readyState === WebSocket.OPEN) {
          onOpen()
        } else {
          ws!.onopen = onOpen
          ws!.onerror = () => reject(new Error('WebSocket 连接失败'))
        }
      })

      // 监听流式响应
      const assistantIndex = messages.length + 1
      await new Promise<void>((resolve) => {
        const handler = (event: MessageEvent) => {
          const data = JSON.parse(event.data)
          if (data.type === 'chunk') {
            setMessages(prev => {
              const next = [...prev]
              next[assistantIndex] = {
                type: 'assistant',
                content: (next[assistantIndex]?.content || '') + data.content,
              }
              return next
            })
          } else if (data.type === 'error') {
            setMessages(prev => {
              const next = [...prev]
              next[assistantIndex] = {
                type: 'assistant',
                content: `⚠️ ${data.content}`,
              }
              return next
            })
            ws!.removeEventListener('message', handler)
            resolve()
          } else if (data.type === 'done') {
            if (data.sessionId) {
              setSessionId(data.sessionId)
            }
            ws!.removeEventListener('message', handler)
            resolve()
          }
        }
        ws!.addEventListener('message', handler)
      })
    } catch (error) {
      console.error('Chat error:', error)
      setMessages(prev => {
        const next = [...prev]
        if (next.length && next[next.length - 1].type === 'assistant' && next[next.length - 1].content === '') {
          next[next.length - 1] = {
            type: 'assistant',
            content: '⚠️ 连接后端失败，请确保后端服务正在运行。',
          }
        } else {
          next.push({ type: 'assistant', content: '⚠️ 连接后端失败，请确保后端服务正在运行。' })
        }
        return next
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="h-screen flex flex-col">
      <div className="p-6 border-b bg-white">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-bold text-slate-900">智能对话</h1>
            <p className="text-slate-500 text-sm">选择 Agent 开始对话</p>
          </div>
          <div className="flex items-center gap-3">
            {/* Agent 选择器 */}
            <select
              value={selectedAgent}
              onChange={(e) => setSelectedAgent(e.target.value)}
              disabled={isLoading}
              className="px-3 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
            >
              {agents.length === 0 ? (
                <option value="content-creator">内容创作助手</option>
              ) : (
                agents.map(a => (
                  <option key={a.id} value={a.id}>{a.name}</option>
                ))
              )}
            </select>
            {/* 知识库开关 */}
            <button
              onClick={() => setUseKnowledge(!useKnowledge)}
              className={`flex items-center gap-1.5 px-3 py-2 rounded-lg text-sm border transition-colors ${
                useKnowledge
                  ? 'bg-blue-50 border-blue-300 text-blue-700'
                  : 'border-slate-200 text-slate-500 hover:bg-slate-50'
              }`}
            >
              <BookOpen className="w-4 h-4" />
              知识库
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 overflow-auto p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-full text-slate-400">
            <p>开始你的第一次对话吧</p>
            {useKnowledge && (
              <p className="text-xs mt-2 text-blue-400">📚 知识库已开启，回答将参考 Vault 文档</p>
            )}
          </div>
        ) : (
          messages.map((msg, i) => (
            <div
              key={i}
              className={`max-w-3xl ${
                msg.type === 'user' ? 'ml-auto' : 'mr-auto'
              }`}
            >
              <div
                className={`px-4 py-3 rounded-2xl ${
                  msg.type === 'user'
                    ? 'bg-blue-600 text-white'
                    : 'bg-white border text-slate-800'
                }`}
              >
                <p className="whitespace-pre-wrap">{msg.content}</p>
              </div>
            </div>
          ))
        )}

        {isLoading && messages[messages.length - 1]?.type !== 'assistant' && (
          <div className="max-w-3xl mr-auto">
            <div className="flex items-center gap-2 px-4 py-3 bg-white border rounded-2xl text-slate-500">
              <Loader2 className="w-4 h-4 animate-spin" />
              <span>正在思考...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="p-6 border-t bg-white">
        <div className="max-w-4xl mx-auto flex gap-3">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSend()}
            placeholder="输入你的消息..."
            disabled={isLoading}
            className="flex-1 px-4 py-3 border rounded-xl focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
          />
          <button
            onClick={handleSend}
            disabled={isLoading || !message.trim()}
            className="px-6 py-3 bg-blue-600 text-white rounded-xl hover:bg-blue-700 transition-colors flex items-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? (
              <Loader2 className="w-4 h-4 animate-spin" />
            ) : (
              <Send className="w-4 h-4" />
            )}
            发送
          </button>
        </div>
      </div>
    </div>
  )
}
