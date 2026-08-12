import React, { useState, useEffect } from 'react'
import { Bot, Zap, History, Loader2 } from 'lucide-react'

interface Skill {
  id: string
  name: string
  description: string
  version: string
  enabled: boolean
  path: string
}

export const SkillsPage: React.FC = () => {
  const [skills, setSkills] = useState<Skill[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const loadSkills = async () => {
      try {
        const res = await fetch('/api/v1/skills')
        const data = await res.json()
        if (data.success) {
          setSkills(data.data)
        }
      } catch (e) {
        console.error('加载 Skills 失败', e)
      } finally {
        setLoading(false)
      }
    }
    loadSkills()
  }, [])

  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-slate-900 mb-2">Skills</h1>
        <p className="text-slate-500">管理和使用自定义 Skills</p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center py-16 text-slate-400">
          <Loader2 className="w-6 h-6 animate-spin mr-2" /> 加载中...
        </div>
      ) : skills.length === 0 ? (
        <div className="text-center py-16 text-slate-400">暂无 Skill</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
          {skills.map((skill) => (
            <div
              key={skill.id}
              className="bg-white rounded-xl p-6 shadow-sm border border-slate-100"
            >
              <div className="flex items-start justify-between mb-4">
                <div className="p-3 bg-blue-50 rounded-lg">
                  <Bot className="w-6 h-6 text-blue-600" />
                </div>
                <div className={`px-2 py-1 rounded-full text-xs font-medium ${
                  skill.enabled ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                }`}>
                  {skill.enabled ? '已启用' : '已禁用'}
                </div>
              </div>
              <h3 className="font-semibold text-slate-900 mb-1">{skill.name}</h3>
              <p className="text-xs text-slate-400 mb-2">{skill.id} · v{skill.version}</p>
              <p className="text-sm text-slate-500 mb-4">{skill.description}</p>
              <button className="w-full py-2 text-blue-600 hover:bg-blue-50 rounded-lg transition-colors flex items-center justify-center gap-2">
                <Zap className="w-4 h-4" />
                配置
              </button>
            </div>
          ))}
        </div>
      )}

      <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
        <h2 className="text-lg font-semibold text-slate-900 mb-4 flex items-center gap-2">
          <History className="w-5 h-5" />
          调用日志
        </h2>
        <div className="text-sm text-slate-500">
          暂无调用记录
        </div>
      </div>
    </div>
  )
}
