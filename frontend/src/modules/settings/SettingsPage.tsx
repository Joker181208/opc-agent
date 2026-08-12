import React, { useState, useEffect } from 'react'
import { Key, Database, Palette, Save, CheckCircle2 } from 'lucide-react'

const tabs = [
  { id: 'api', name: 'API Keys', icon: Key },
  { id: 'vault', name: '知识库', icon: Database },
  { id: 'general', name: '通用设置', icon: Palette },
]

export const SettingsPage: React.FC = () => {
  const [activeTab, setActiveTab] = useState('api')
  const [anthropicKey, setAnthropicKey] = useState('')
  const [openaiKey, setOpenaiKey] = useState('')
  const [deepseekKey, setDeepseekKey] = useState('')
  const [vaultPath, setVaultPath] = useState('')
  const [saving, setSaving] = useState(false)
  const [config, setConfig] = useState<any>(null)

  // 读取配置
  useEffect(() => {
    fetch('/api/v1/config')
      .then(res => res.json())
      .then(data => {
        if (data.success && data.data?.env) {
          setConfig(data.data.env)
          // 回填：vault 路径
          if (data.data.env.vaultPath) {
            setVaultPath(data.data.env.vaultPath)
          }
        }
        // 回填：已保存的自定义配置（API Keys 等）
        const configs = data.data?.configs || []
        for (const c of configs) {
          if (c.key === 'anthropic_api_key') setAnthropicKey(c.value || '')
          if (c.key === 'openai_api_key') setOpenaiKey(c.value || '')
          if (c.key === 'deepseek_api_key') setDeepseekKey(c.value || '')
          if (c.key === 'obsidian_vault_path') setVaultPath(c.value || '')
        }
      })
      .catch(err => console.error('Failed to fetch config:', err))
  }, [])

  const handleSave = async () => {
    setSaving(true)
    try {
      // 保存各配置项到后端 /config
      const items = [
        { key: 'anthropic_api_key', value: anthropicKey, category: 'api', is_secret: true },
        { key: 'openai_api_key', value: openaiKey, category: 'api', is_secret: true },
        { key: 'deepseek_api_key', value: deepseekKey, category: 'api', is_secret: true },
        { key: 'obsidian_vault_path', value: vaultPath, category: 'vault', is_secret: false },
      ]

      let allOk = true
      for (const item of items) {
        if (!item.value) continue // 空值不保存
        const res = await fetch('/api/v1/config', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(item),
        })
        const data = await res.json()
        if (!data.success) allOk = false
      }

      alert(allOk ? '设置已保存！API Key 变更需重启后端服务生效。' : '部分设置保存失败')
    } catch (e) {
      console.error('保存失败', e)
      alert('保存失败，请检查后端服务')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">设置</h1>
        <p className="text-slate-500">配置应用和 API</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-4 gap-8">
        <div className="lg:col-span-1">
          <div className="bg-white rounded-xl p-4 shadow-sm border border-slate-100">
            <nav className="space-y-1">
              {tabs.map((tab) => (
                <button
                  key={tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                    activeTab === tab.id
                      ? 'bg-blue-50 text-blue-700'
                      : 'text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  <tab.icon className="w-5 h-5" />
                  <span>{tab.name}</span>
                </button>
              ))}
            </nav>
          </div>
        </div>

        <div className="lg:col-span-3">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
            {activeTab === 'api' && (
              <div className="space-y-6">
                {/* DeepSeek API Key */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-slate-700">
                      DeepSeek API Key
                    </label>
                    {config?.hasDeepSeekKey && (
                      <span className="flex items-center gap-1 text-green-600 text-sm">
                        <CheckCircle2 className="w-4 h-4" />
                        已配置
                      </span>
                    )}
                  </div>
                  <input
                    type="password"
                    value={deepseekKey}
                    onChange={(e) => setDeepseekKey(e.target.value)}
                    placeholder="sk-..."
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="mt-1 text-sm text-slate-500">
                    用于 DeepSeek 模型调用（推荐使用）
                  </p>
                </div>

                {/* Anthropic API Key */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-slate-700">
                      Anthropic API Key (可选)
                    </label>
                    {config?.hasAnthropicKey && (
                      <span className="flex items-center gap-1 text-green-600 text-sm">
                        <CheckCircle2 className="w-4 h-4" />
                        已配置
                      </span>
                    )}
                  </div>
                  <input
                    type="password"
                    value={anthropicKey}
                    onChange={(e) => setAnthropicKey(e.target.value)}
                    placeholder="sk-ant-..."
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="mt-1 text-sm text-slate-500">
                    用于 Claude 模型调用
                  </p>
                </div>

                {/* OpenAI API Key */}
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-slate-700">
                      OpenAI API Key (可选)
                    </label>
                    {config?.hasOpenAIKey && (
                      <span className="flex items-center gap-1 text-green-600 text-sm">
                        <CheckCircle2 className="w-4 h-4" />
                        已配置
                      </span>
                    )}
                  </div>
                  <input
                    type="password"
                    value={openaiKey}
                    onChange={(e) => setOpenaiKey(e.target.value)}
                    placeholder="sk-..."
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="mt-1 text-sm text-slate-500">
                    用于 GPT 模型调用
                  </p>
                </div>

                <div className="p-4 bg-blue-50 rounded-lg">
                  <p className="text-sm text-blue-700">
                    💡 提示：API Keys 目前在后端的 .env 文件中配置。保存后需要重启后端服务。
                  </p>
                </div>
              </div>
            )}

            {activeTab === 'vault' && (
              <div className="space-y-6">
                <div>
                  <div className="flex items-center justify-between mb-2">
                    <label className="block text-sm font-medium text-slate-700">
                      Obsidian Vault 路径
                    </label>
                    {config?.vaultPath && (
                      <span className="flex items-center gap-1 text-green-600 text-sm">
                        <CheckCircle2 className="w-4 h-4" />
                        已配置
                      </span>
                    )}
                  </div>
                  <input
                    type="text"
                    value={vaultPath}
                    onChange={(e) => setVaultPath(e.target.value)}
                    placeholder="D:/Obsidian/MyVault"
                    className="w-full px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  />
                  <p className="mt-1 text-sm text-slate-500">
                    你的 Obsidian 知识库文件夹路径
                  </p>
                </div>
              </div>
            )}

            {activeTab === 'general' && (
              <div className="text-slate-500">
                更多设置功能开发中...
              </div>
            )}

            <div className="mt-8 pt-6 border-t">
              <button
                onClick={handleSave}
                disabled={saving}
                className="flex items-center gap-2 px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50"
              >
                <Save className="w-5 h-5" />
                {saving ? '保存中...' : '保存设置'}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
