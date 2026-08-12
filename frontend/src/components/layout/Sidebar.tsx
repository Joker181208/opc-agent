import React from 'react'
import { NavLink } from 'react-router-dom'
import {
  LayoutDashboard,
  MessageSquare,
  Sparkles,
  TrendingUp,
  FileText,
  BookOpen,
  Settings,
  Bot,
} from 'lucide-react'

const navItems = [
  { path: '/', icon: LayoutDashboard, label: '仪表盘' },
  { path: '/chat', icon: MessageSquare, label: '智能对话' },
  { path: '/content', icon: Sparkles, label: '内容创作' },
  { path: '/ads', icon: TrendingUp, label: '投流分析' },
  { path: '/reports', icon: FileText, label: '复盘报告' },
  { path: '/knowledge', icon: BookOpen, label: '知识库' },
  { path: '/skills', icon: Bot, label: 'Skills' },
  { path: '/settings', icon: Settings, label: '设置' },
]

export const Sidebar: React.FC = () => {
  return (
    <div className="w-64 bg-slate-900 text-white h-screen flex flex-col">
      <div className="p-6 border-b border-slate-700">
        <h1 className="text-xl font-bold flex items-center gap-2">
          <Sparkles className="w-6 h-6 text-blue-400" />
          新媒体运营 OPC
        </h1>
      </div>
      <nav className="flex-1 p-4 space-y-1">
        {navItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            end={item.path === '/'}
            className={({ isActive }) =>
              `flex items-center gap-3 px-4 py-3 rounded-lg transition-colors ${
                isActive
                  ? 'bg-blue-600 text-white'
                  : 'text-slate-300 hover:bg-slate-800'
              }`
            }
          >
            <item.icon className="w-5 h-5" />
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="p-4 border-t border-slate-700 text-sm text-slate-400">
        <p>v1.0.0</p>
      </div>
    </div>
  )
}
