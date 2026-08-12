import React from 'react'
import { Link } from 'react-router-dom'
import {
  Sparkles,
  TrendingUp,
  FileText,
  BookOpen,
  ArrowRight,
} from 'lucide-react'

const quickActions = [
  {
    title: '内容创作',
    description: '生成小红书文案或抖音脚本',
    icon: Sparkles,
    to: '/content',
    color: 'text-pink-500',
    bg: 'bg-pink-50',
  },
  {
    title: '投流分析',
    description: '上传数据，分析投放效果',
    icon: TrendingUp,
    to: '/ads',
    color: 'text-blue-500',
    bg: 'bg-blue-50',
  },
  {
    title: '复盘报告',
    description: '生成周/月度复盘报告',
    icon: FileText,
    to: '/reports',
    color: 'text-green-500',
    bg: 'bg-green-50',
  },
  {
    title: '知识库',
    description: '管理你的 Obsidian 文档',
    icon: BookOpen,
    to: '/knowledge',
    color: 'text-purple-500',
    bg: 'bg-purple-50',
  },
]

export const DashboardPage: React.FC = () => {
  return (
    <div className="p-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-slate-900 mb-2">
          欢迎回来！
        </h1>
        <p className="text-slate-600">
          这是你的新媒体运营工作台，开始今天的工作吧。
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {quickActions.map((action) => (
          <Link
            key={action.title}
            to={action.to}
            className="bg-white rounded-xl p-6 shadow-sm hover:shadow-md transition-shadow border border-slate-100"
          >
            <div className={`w-12 h-12 rounded-lg ${action.bg} flex items-center justify-center mb-4`}>
              <action.icon className={`w-6 h-6 ${action.color}`} />
            </div>
            <h3 className="font-semibold text-slate-900 mb-1">{action.title}</h3>
            <p className="text-sm text-slate-500 mb-3">{action.description}</p>
            <div className="flex items-center text-blue-600 text-sm font-medium">
              开始使用 <ArrowRight className="w-4 h-4 ml-1" />
            </div>
          </Link>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">
            数据概览
          </h2>
          <div className="text-slate-500 text-sm">
            <p>数据统计功能开发中...</p>
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border border-slate-100">
          <h2 className="text-lg font-semibold text-slate-900 mb-4">
            最近活动
          </h2>
          <div className="text-slate-500 text-sm">
            <p>最近活动记录功能开发中...</p>
          </div>
        </div>
      </div>
    </div>
  )
}
