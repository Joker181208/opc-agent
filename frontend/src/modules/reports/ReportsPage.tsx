import React, { useState, useEffect } from 'react'
import { FileText, Calendar, History, Loader2, Download } from 'lucide-react'

interface ReportItem {
  id: string
  reportType: string
  startDate: string
  endDate: string
  markdownContent: string | null
  filePath: string | null
  createdAt: string
}

const typeNames: Record<string, string> = {
  weekly: '周报',
  monthly: '月报',
  custom: '自定义',
}

export const ReportsPage: React.FC = () => {
  const [reportType, setReportType] = useState('weekly')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [format, setFormat] = useState('markdown')
  const [loading, setLoading] = useState(false)
  const [generated, setGenerated] = useState<{ markdown: string; filePath: string | null } | null>(null)
  const [history, setHistory] = useState<ReportItem[]>([])

  // 加载历史
  useEffect(() => {
    fetch('/api/v1/reports/history?limit=10')
      .then(res => res.json())
      .then(data => {
        if (data.success) setHistory(data.data)
      })
      .catch(e => console.error('加载历史失败', e))
  }, [])

  const handleGenerate = async () => {
    if (!startDate || !endDate) return
    setLoading(true)
    setGenerated(null)
    try {
      const res = await fetch('/api/v1/reports/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reportType, startDate, endDate, format }),
      })
      const data = await res.json()
      if (data.success) {
        setGenerated({
          markdown: data.data.markdownContent,
          filePath: data.data.filePath,
        })
        // 刷新历史
        const histRes = await fetch('/api/v1/reports/history?limit=10')
        const histData = await histRes.json()
        if (histData.success) setHistory(histData.data)
      } else {
        alert(data.detail || '生成失败')
      }
    } catch (e) {
      console.error('生成失败', e)
      alert('生成失败，请检查后端服务')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">复盘报告</h1>
        <p className="text-slate-500">生成周/月度运营复盘报告</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h2 className="text-lg font-semibold text-slate-900 mb-6">生成报告</h2>

            <div className="space-y-6">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-3">报告类型</label>
                <div className="flex gap-3">
                  {[
                    { id: 'weekly', name: '周报', icon: Calendar },
                    { id: 'monthly', name: '月报', icon: Calendar },
                    { id: 'custom', name: '自定义', icon: FileText },
                  ].map((t) => (
                    <button
                      key={t.id}
                      onClick={() => setReportType(t.id)}
                      className={`flex items-center gap-2 px-4 py-3 rounded-lg border-2 transition-colors ${
                        reportType === t.id
                          ? 'border-blue-500 bg-blue-50'
                          : 'border-slate-200 hover:border-slate-300'
                      }`}
                    >
                      <t.icon className="w-4 h-4" />
                      <span>{t.name}</span>
                    </button>
                  ))}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-2">开始日期</label>
                  <input
                    type="date"
                    value={startDate}
                    onChange={(e) => setStartDate(e.target.value)}
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-slate-700 mb-2">结束日期</label>
                  <input
                    type="date"
                    value={endDate}
                    onChange={(e) => setEndDate(e.target.value)}
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                </div>
              </div>

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">输出格式</label>
                <div className="flex gap-3">
                  <button
                    onClick={() => setFormat('markdown')}
                    className={`px-4 py-2 rounded-lg border-2 text-sm ${
                      format === 'markdown'
                        ? 'border-blue-500 bg-blue-50 text-blue-700'
                        : 'border-slate-200 text-slate-500'
                    }`}
                  >
                    Markdown
                  </button>
                  <button
                    onClick={() => setFormat('pptx')}
                    className={`px-4 py-2 rounded-lg border-2 text-sm ${
                      format === 'pptx'
                        ? 'border-blue-500 bg-blue-50 text-blue-700'
                        : 'border-slate-200 text-slate-500'
                    }`}
                  >
                    PPTX
                  </button>
                </div>
              </div>

              <button
                onClick={handleGenerate}
                disabled={loading || !startDate || !endDate}
                className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors flex items-center justify-center gap-2 disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <FileText className="w-5 h-5" />}
                {loading ? '生成中...' : '生成报告'}
              </button>
            </div>
          </div>

          {generated && (
            <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100 mt-6">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-slate-900">生成结果</h3>
                {generated.filePath && (
                  <a
                    href={`/exports/${generated.filePath}`}
                    className="flex items-center gap-2 px-3 py-2 text-sm bg-green-50 text-green-700 rounded-lg hover:bg-green-100"
                  >
                    <Download className="w-4 h-4" />
                    下载 PPTX
                  </a>
                )}
              </div>
              <div className="bg-slate-50 rounded-lg p-4 text-sm text-slate-700 whitespace-pre-wrap max-h-96 overflow-auto">
                {generated.markdown}
              </div>
            </div>
          )}
        </div>

        <div className="space-y-6">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
              <History className="w-5 h-5" />
              历史报告
            </h3>
            {history.length === 0 ? (
              <div className="text-sm text-slate-500">暂无历史报告</div>
            ) : (
              <div className="space-y-2">
                {history.map((item) => (
                  <div key={item.id} className="p-3 bg-slate-50 rounded-lg">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-slate-700">
                        {typeNames[item.reportType] || item.reportType}
                      </span>
                      {item.filePath && (
                        <a
                          href={`/exports/${item.filePath}`}
                          className="text-xs text-green-600 hover:underline flex items-center gap-1"
                        >
                          <Download className="w-3 h-3" /> PPTX
                        </a>
                      )}
                    </div>
                    <p className="text-xs text-slate-400 mt-1">
                      {item.startDate} 至 {item.endDate}
                    </p>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
