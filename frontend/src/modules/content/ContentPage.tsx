import React, { useState, useEffect } from 'react'
import { Sparkles, History, Copy, CheckCircle2 } from 'lucide-react'

const platforms = [
  { id: 'xiaohongshu', name: '小红书', color: 'text-red-500', bg: 'bg-red-50' },
  { id: 'douyin', name: '抖音', color: 'text-black', bg: 'bg-gray-50' },
]

const contentTypes = [
  { id: 'idea', name: '选题灵感' },
  { id: 'title', name: '标题' },
  { id: 'caption', name: '文案' },
  { id: 'script', name: '脚本' },
]

interface HistoryItem {
  id: string
  platform: string
  content_type: string
  input_prompt?: string
  output_content: string
  variants?: string[]
  rating?: number
  created_at: string
}

export const ContentPage: React.FC = () => {
  const [platform, setPlatform] = useState('xiaohongshu')
  const [contentType, setContentType] = useState('caption')
  const [topic, setTopic] = useState('')
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState<string | null>(null)
  const [variants, setVariants] = useState<string[]>([])
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [copied, setCopied] = useState(false)

  // 加载历史记录
  useEffect(() => {
    loadHistory()
  }, [platform])

  const loadHistory = async () => {
    try {
      const response = await fetch(`/api/v1/content/history?platform=${platform}&limit=10`)
      const data = await response.json()
      if (data.success) {
        setHistory(data.data)
      }
    } catch (error) {
      console.error('加载历史失败:', error)
    }
  }

  const handleGenerate = async () => {
    if (!topic) return
    setLoading(true)
    setResult(null)
    setVariants([])
    setCopied(false)

    try {
      const response = await fetch('/api/v1/content/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          platform,
          contentType,
          topic,
          useKnowledge: false,
        }),
      })

      const data = await response.json()
      if (data.success) {
        setResult(data.content)
        setVariants(data.variants || [])
        loadHistory() // 刷新历史记录
      } else {
        setResult(data.message || '生成失败，请稍后再试')
      }
    } catch (error) {
      console.error('生成失败:', error)
      setResult('生成失败，请检查后端是否运行')
    } finally {
      setLoading(false)
    }
  }

  const handleCopy = () => {
    if (!result) return
    navigator.clipboard.writeText(result)
    setCopied(true)
    setTimeout(() => setCopied(false), 2000)
  }

  const handleHistoryClick = (item: HistoryItem) => {
    setPlatform(item.platform)
    setContentType(item.content_type)
    setTopic(item.input_prompt || '')
    setResult(item.output_content)
    setVariants(item.variants || [])
  }

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr)
    return date.toLocaleString('zh-CN')
  }

  const getPlatformName = (id: string) => platforms.find(p => p.id === id)?.name || id
  const getContentTypeName = (id: string) => contentTypes.find(t => t.id === id)?.name || id

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">内容创作</h1>
        <p className="text-slate-500">AI 帮你创作小红书文案或抖音脚本</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          {/* 创作表单 */}
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <div className="space-y-6">
              {/* 平台选择 */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-3">
                  选择平台
                </label>
                <div className="flex gap-3">
                  {platforms.map((p) => (
                    <button
                      key={p.id}
                      onClick={() => setPlatform(p.id)}
                      className={`flex items-center gap-2 px-4 py-3 rounded-lg border-2 transition-colors ${
                        platform === p.id
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-slate-200 hover:border-slate-300'
                      }`}
                    >
                      <span className={`font-medium ${p.color}`}>{p.name}</span>
                    </button>
                  ))}
                </div>
              </div>

              {/* 内容类型选择 */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-3">
                  内容类型
                </label>
                <div className="flex gap-2 flex-wrap">
                  {contentTypes.map((t) => (
                    <button
                      key={t.id}
                      onClick={() => setContentType(t.id)}
                      className={`px-4 py-2 rounded-lg border-2 transition-colors ${
                        contentType === t.id
                          ? 'border-blue-500 bg-blue-50 text-blue-700'
                          : 'border-slate-200 hover:border-slate-300 text-slate-600'
                      }`}
                    >
                      {t.name}
                    </button>
                  ))}
                </div>
              </div>

              {/* 主题输入 */}
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">
                  主题/产品
                </label>
                <textarea
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  placeholder="描述你想创作的内容主题或产品特点..."
                  rows={4}
                  className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>

              {/* 生成按钮 */}
              <button
                onClick={handleGenerate}
                disabled={loading || !topic}
                className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Sparkles className="w-5 h-5" />
                {loading ? '生成中...' : '生成内容'}
              </button>
            </div>
          </div>

          {/* 生成结果 */}
          {result && (
            <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-slate-900">生成结果</h3>
                <button
                  onClick={handleCopy}
                  className="flex items-center gap-2 px-3 py-1.5 text-sm text-slate-600 hover:text-blue-600 hover:bg-blue-50 rounded-lg transition-colors"
                >
                  {copied ? (
                    <>
                      <CheckCircle2 className="w-4 h-4" />
                      已复制
                    </>
                  ) : (
                    <>
                      <Copy className="w-4 h-4" />
                      复制
                    </>
                  )}
                </button>
              </div>
              <pre className="whitespace-pre-wrap text-slate-700 bg-slate-50 p-4 rounded-lg text-sm leading-relaxed">
                {result}
              </pre>

              {/* 变体列表 */}
              {variants.length > 0 && (
                <div className="mt-6">
                  <h4 className="text-sm font-medium text-slate-700 mb-3">推荐变体</h4>
                  <div className="space-y-2">
                    {variants.map((variant, i) => (
                      <div
                        key={i}
                        className="p-3 bg-blue-50 rounded-lg text-sm text-blue-800 cursor-pointer hover:bg-blue-100 transition-colors"
                        onClick={() => {
                          navigator.clipboard.writeText(variant)
                          setCopied(true)
                          setTimeout(() => setCopied(false), 2000)
                        }}
                      >
                        {variant}
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* 历史记录 */}
        <div className="space-y-6">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
              <History className="w-5 h-5" />
              历史记录
            </h3>
            <div className="space-y-3 max-h-[600px] overflow-y-auto">
              {history.length === 0 ? (
                <div className="text-sm text-slate-400 text-center py-8">
                  暂无历史记录
                </div>
              ) : (
                history.map((item) => (
                  <div
                    key={item.id}
                    className="p-3 border rounded-lg hover:bg-slate-50 cursor-pointer transition-colors"
                    onClick={() => handleHistoryClick(item)}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <span className="text-xs px-2 py-0.5 bg-slate-100 text-slate-600 rounded">
                        {getPlatformName(item.platform)}
                      </span>
                      <span className="text-xs px-2 py-0.5 bg-blue-100 text-blue-600 rounded">
                        {getContentTypeName(item.content_type)}
                      </span>
                    </div>
                    <p className="text-sm text-slate-700 line-clamp-2">
                      {item.input_prompt || item.output_content.slice(0, 100)}...
                    </p>
                    <p className="text-xs text-slate-400 mt-1">
                      {formatDate(item.created_at)}
                    </p>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
