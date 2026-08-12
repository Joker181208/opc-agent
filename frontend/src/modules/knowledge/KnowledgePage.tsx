import React, { useState, useEffect, useCallback } from 'react'
import { BookOpen, Folder, FileText, Search, RefreshCw, Loader2, ChevronLeft } from 'lucide-react'

interface VaultItem {
  name: string
  path: string
  isDir: boolean
  modified: number
}

interface SearchResult {
  content: string
  source: string
  score: number
}

interface Stats {
  total_chunks: number
  total_files: number
  vocabulary: number
}

export const KnowledgePage: React.FC = () => {
  const [currentPath, setCurrentPath] = useState('')
  const [items, setItems] = useState<VaultItem[]>([])
  const [fileContent, setFileContent] = useState<string | null>(null)
  const [viewingFile, setViewingFile] = useState<string | null>(null)
  const [searchQuery, setSearchQuery] = useState('')
  const [searchResults, setSearchResults] = useState<SearchResult[]>([])
  const [searching, setSearching] = useState(false)
  const [syncing, setSyncing] = useState(false)
  const [stats, setStats] = useState<Stats | null>(null)
  const [loading, setLoading] = useState(false)

  const loadFiles = useCallback(async (path: string) => {
    setLoading(true)
    try {
      const res = await fetch(`/api/v1/knowledge/files?path=${encodeURIComponent(path)}`)
      const data = await res.json()
      if (data.success) {
        setItems(data.data)
      }
    } catch (e) {
      console.error('加载文件失败', e)
    } finally {
      setLoading(false)
    }
  }, [])

  const loadStats = useCallback(async () => {
    try {
      const res = await fetch('/api/v1/knowledge/stats')
      const data = await res.json()
      if (data.success) {
        setStats(data.data)
      }
    } catch (e) {
      console.error('加载统计失败', e)
    }
  }, [])

  useEffect(() => {
    loadFiles(currentPath)
    loadStats()
  }, [currentPath, loadFiles, loadStats])

  const handleSync = async () => {
    setSyncing(true)
    try {
      const res = await fetch('/api/v1/knowledge/sync', { method: 'POST' })
      const data = await res.json()
      if (data.success) {
        alert(`同步完成：${data.data.indexed} 块，${data.data.files} 个文件`)
        loadStats()
        loadFiles(currentPath)
      }
    } catch (e) {
      alert('同步失败')
    } finally {
      setSyncing(false)
    }
  }

  const handleSearch = async () => {
    if (!searchQuery.trim()) return
    setSearching(true)
    setSearchResults([])
    try {
      const res = await fetch('/api/v1/knowledge/search', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery, limit: 5 }),
      })
      const data = await res.json()
      if (data.success) {
        setSearchResults(data.data)
      }
    } catch (e) {
      console.error('搜索失败', e)
    } finally {
      setSearching(false)
    }
  }

  const handleItemClick = async (item: VaultItem) => {
    if (item.isDir) {
      setCurrentPath(item.path)
      setViewingFile(null)
      setFileContent(null)
    } else {
      // 读取文件内容
      try {
        const res = await fetch(`/api/v1/knowledge/read?path=${encodeURIComponent(item.path)}`)
        const data = await res.json()
        if (data.success) {
          setFileContent(data.data.content)
          setViewingFile(item.path)
        } else {
          alert(data.detail || '读取失败')
        }
      } catch (e) {
        alert('读取失败')
      }
    }
  }

  const handleBack = () => {
    if (viewingFile) {
      setViewingFile(null)
      setFileContent(null)
      return
    }
    if (currentPath.includes('/')) {
      setCurrentPath(currentPath.split('/').slice(0, -1).join('/'))
    } else {
      setCurrentPath('')
    }
  }

  return (
    <div className="p-8">
      <div className="mb-8 flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-slate-900 mb-2">知识库</h1>
          <p className="text-slate-500">
            管理你的 Obsidian Vault 文档
            {stats && (
              <span className="ml-3 text-xs text-slate-400">
                {stats.total_files} 文件 · {stats.total_chunks} 块 · {stats.vocabulary} 词
              </span>
            )}
          </p>
        </div>
        <button
          onClick={handleSync}
          disabled={syncing}
          className="flex items-center gap-2 px-4 py-2 bg-slate-100 hover:bg-slate-200 rounded-lg transition-colors disabled:opacity-50"
        >
          {syncing ? <Loader2 className="w-4 h-4 animate-spin" /> : <RefreshCw className="w-4 h-4" />}
          同步
        </button>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* 左侧：文件浏览 */}
        <div>
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold text-slate-900 flex items-center gap-2">
                <Folder className="w-5 h-5" />
                {viewingFile ? '文件内容' : `文档列表 ${currentPath ? '(' + currentPath + ')' : ''}`}
              </h3>
              {(currentPath || viewingFile) && (
                <button onClick={handleBack} className="flex items-center gap-1 text-sm text-blue-600 hover:underline">
                  <ChevronLeft className="w-4 h-4" /> 返回
                </button>
              )}
            </div>

            {viewingFile && fileContent !== null ? (
              <pre className="text-sm text-slate-700 whitespace-pre-wrap font-mono bg-slate-50 p-4 rounded-lg max-h-96 overflow-auto">
                {fileContent}
              </pre>
            ) : loading ? (
              <div className="flex items-center justify-center py-8 text-slate-400">
                <Loader2 className="w-5 h-5 animate-spin mr-2" /> 加载中...
              </div>
            ) : items.length === 0 ? (
              <div className="text-sm text-slate-400 py-8 text-center">暂无文件</div>
            ) : (
              <div className="space-y-1 max-h-96 overflow-auto">
                {items.map((item) => (
                  <div
                    key={item.path}
                    onClick={() => handleItemClick(item)}
                    className="flex items-center gap-3 px-4 py-2 rounded-lg hover:bg-slate-50 cursor-pointer"
                  >
                    {item.isDir ? (
                      <Folder className="w-5 h-5 text-amber-500" />
                    ) : (
                      <FileText className="w-5 h-5 text-slate-400" />
                    )}
                    <span className="text-slate-700 text-sm">{item.name}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>

        {/* 右侧：搜索 */}
        <div>
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100 mb-6">
            <div className="relative mb-4">
              <Search className="w-5 h-5 absolute left-4 top-1/2 -translate-y-1/2 text-slate-400" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
                placeholder="搜索文档内容..."
                className="w-full pl-12 pr-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>
            <button
              onClick={handleSearch}
              disabled={searching || !searchQuery.trim()}
              className="w-full py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 flex items-center justify-center gap-2"
            >
              {searching ? <Loader2 className="w-4 h-4 animate-spin" /> : <Search className="w-4 h-4" />}
              检索
            </button>
          </div>

          {searchResults.length > 0 && (
            <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
              <div className="flex items-center gap-2 text-slate-700 mb-4">
                <BookOpen className="w-5 h-5" />
                <span className="text-sm font-medium">检索结果 ({searchResults.length})</span>
              </div>
              <div className="space-y-3 max-h-80 overflow-auto">
                {searchResults.map((result, i) => (
                  <div key={i} className="p-3 bg-slate-50 rounded-lg">
                    <div className="flex items-center justify-between mb-1">
                      <span className="text-xs text-blue-600">{result.source}</span>
                      <span className="text-xs text-slate-400">相关度 {result.score}</span>
                    </div>
                    <p className="text-sm text-slate-700 line-clamp-3">{result.content}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
