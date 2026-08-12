import React, { useState } from 'react'
import { Upload, TrendingUp, FileSpreadsheet, Loader2 } from 'lucide-react'

const platforms = [
  { id: 'jvguang', name: '聚光', color: 'text-red-500' },
  { id: 'doujia', name: '抖加', color: 'text-black' },
]

interface Summary {
  totalSpend: number
  totalImpressions: number
  totalClicks: number
  totalConversions: number
  ctr: number
  cpc: number
  cpm: number
  days: number
  plans: number
  records: number
}

interface ByPlan {
  plan: string
  spend: number
  impressions: number
  clicks: number
  conversions: number
}

interface AnalyzeData {
  summary: Summary
  byDate: any[]
  byPlan: ByPlan[]
  suggestions: string[]
}

export const AdsPage: React.FC = () => {
  const [platform, setPlatform] = useState('jvguang')
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  const [analyzing, setAnalyzing] = useState(false)
  const [uploadMsg, setUploadMsg] = useState('')
  const [data, setData] = useState<AnalyzeData | null>(null)
  const [plan, setPlan] = useState('')
  const [planLoading, setPlanLoading] = useState(false)
  const [budget, setBudget] = useState('1000')
  const [goals, setGoals] = useState('')

  const handleUpload = async () => {
    if (!file) return
    setUploading(true)
    setUploadMsg('')
    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('platform', platform)

      const res = await fetch('/api/v1/ads/upload', {
        method: 'POST',
        body: formData,
      })
      const result = await res.json()
      if (result.success) {
        setUploadMsg(result.message)
        // 上传后自动分析
        await runAnalyze()
      } else {
        setUploadMsg(result.detail || '上传失败')
      }
    } catch (e) {
      console.error('上传失败', e)
      setUploadMsg('上传失败，请检查后端服务')
    } finally {
      setUploading(false)
    }
  }

  const runAnalyze = async () => {
    setAnalyzing(true)
    try {
      const res = await fetch('/api/v1/ads/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ platform }),
      })
      const result = await res.json()
      if (result.success) {
        setData(result.data)
      }
    } catch (e) {
      console.error('分析失败', e)
    } finally {
      setAnalyzing(false)
    }
  }

  const handlePlan = async () => {
    if (!budget) return
    setPlanLoading(true)
    setPlan('')
    try {
      const res = await fetch('/api/v1/ads/plan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          platform,
          budget: parseFloat(budget),
          goals: goals || '提升转化率',
        }),
      })
      const result = await res.json()
      if (result.success) {
        setPlan(result.data.plan)
      }
    } catch (e) {
      console.error('生成计划失败', e)
      setPlan('生成计划失败，请稍后重试')
    } finally {
      setPlanLoading(false)
    }
  }

  const s = data?.summary
  const fmt = (n?: number) => (n === undefined ? '--' : n.toLocaleString())

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">投流分析</h1>
        <p className="text-slate-500">上传数据，分析投放效果</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <div className="lg:col-span-2 space-y-6">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">上传数据</h2>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-3">选择平台</label>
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

              <div>
                <label className="block text-sm font-medium text-slate-700 mb-2">选择文件</label>
                <div
                  className="border-2 border-dashed border-slate-300 rounded-lg p-8 text-center cursor-pointer hover:border-blue-500 hover:bg-blue-50 transition-colors"
                  onClick={() => document.getElementById('file-input')?.click()}
                >
                  <input
                    id="file-input"
                    type="file"
                    accept=".csv,.xlsx,.xls"
                    className="hidden"
                    onChange={(e) => setFile(e.target.files?.[0] || null)}
                  />
                  <Upload className="w-12 h-12 text-slate-400 mx-auto mb-3" />
                  <p className="text-slate-600 mb-1">
                    {file ? file.name : '点击选择 CSV 或 Excel 文件'}
                  </p>
                  <p className="text-sm text-slate-400">支持 .csv, .xlsx 格式</p>
                </div>
              </div>

              <button
                onClick={handleUpload}
                disabled={!file || uploading || analyzing}
                className="w-full py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2"
              >
                {uploading || analyzing ? <Loader2 className="w-4 h-4 animate-spin" /> : <Upload className="w-4 h-4" />}
                {uploading ? '上传中...' : analyzing ? '分析中...' : '上传并分析'}
              </button>

              {uploadMsg && (
                <p className="text-sm text-blue-600">{uploadMsg}</p>
              )}
            </div>
          </div>

          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h2 className="text-lg font-semibold text-slate-900 mb-4">数据概览</h2>
            {s ? (
              <>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div className="bg-slate-50 rounded-lg p-4">
                    <p className="text-sm text-slate-500 mb-1">总消耗</p>
                    <p className="text-xl font-bold text-slate-900">¥{fmt(s.totalSpend)}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-4">
                    <p className="text-sm text-slate-500 mb-1">曝光</p>
                    <p className="text-xl font-bold text-slate-900">{fmt(s.totalImpressions)}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-4">
                    <p className="text-sm text-slate-500 mb-1">点击</p>
                    <p className="text-xl font-bold text-slate-900">{fmt(s.totalClicks)}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-4">
                    <p className="text-sm text-slate-500 mb-1">转化</p>
                    <p className="text-xl font-bold text-slate-900">{fmt(s.totalConversions)}</p>
                  </div>
                </div>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">CTR</p>
                    <p className="text-lg font-semibold text-slate-900">{(s.ctr * 100).toFixed(2)}%</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">CPC</p>
                    <p className="text-lg font-semibold text-slate-900">¥{s.cpc.toFixed(2)}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">CPM</p>
                    <p className="text-lg font-semibold text-slate-900">¥{s.cpm.toFixed(2)}</p>
                  </div>
                  <div className="bg-slate-50 rounded-lg p-3">
                    <p className="text-xs text-slate-500 mb-1">记录数</p>
                    <p className="text-lg font-semibold text-slate-900">{s.records}</p>
                  </div>
                </div>

                {data && data.byPlan.length > 0 && (
                  <div className="mt-6">
                    <p className="text-sm font-medium text-slate-700 mb-2">计划表现 TOP</p>
                    <div className="space-y-2">
                      {data.byPlan.slice(0, 5).map((p, i) => (
                        <div key={i} className="flex items-center justify-between text-sm">
                          <span className="text-slate-600">{p.plan}</span>
                          <span className="text-slate-400">
                            ¥{fmt(p.spend)} · {p.conversions} 转化
                          </span>
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </>
            ) : (
              <div className="text-sm text-slate-400 py-8 text-center">
                上传并分析数据后显示统计
              </div>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
              <TrendingUp className="w-5 h-5" />
              优化建议
            </h3>
            {data && data.suggestions.length > 0 ? (
              <ul className="space-y-2">
                {data.suggestions.map((sg, i) => (
                  <li key={i} className="text-sm text-slate-600 bg-slate-50 rounded-lg p-3">
                    {sg}
                  </li>
                ))}
              </ul>
            ) : (
              <div className="text-sm text-slate-500">上传数据后查看优化建议</div>
            )}
          </div>

          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <h3 className="font-semibold text-slate-900 mb-4 flex items-center gap-2">
              <FileSpreadsheet className="w-5 h-5" />
              投放计划
            </h3>
            <div className="space-y-3">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">预算（元）</label>
                <input
                  type="number"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">目标</label>
                <input
                  type="text"
                  value={goals}
                  onChange={(e) => setGoals(e.target.value)}
                  placeholder="如：提升新品曝光和转化"
                  className="w-full px-3 py-2 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <button
                onClick={handlePlan}
                disabled={planLoading || !budget}
                className="w-full py-2 bg-slate-800 text-white rounded-lg hover:bg-slate-900 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {planLoading ? <Loader2 className="w-4 h-4 animate-spin" /> : <FileSpreadsheet className="w-4 h-4" />}
                生成投放计划
              </button>
              {plan && (
                <div className="text-sm text-slate-600 bg-slate-50 rounded-lg p-3 whitespace-pre-wrap max-h-64 overflow-auto">
                  {plan}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
