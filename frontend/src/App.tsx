import React from 'react'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { MainLayout } from './components/layout/MainLayout'
import { DashboardPage } from './modules/dashboard/DashboardPage'
import { ChatPage } from './modules/chat/ChatPage'
import { ContentPage } from './modules/content/ContentPage'
import { AdsPage } from './modules/ads/AdsPage'
import { ReportsPage } from './modules/reports/ReportsPage'
import { KnowledgePage } from './modules/knowledge/KnowledgePage'
import { SkillsPage } from './modules/skills/SkillsPage'
import { SettingsPage } from './modules/settings/SettingsPage'
import './styles/globals.css'

const queryClient = new QueryClient()

const App: React.FC = () => {
  return (
    <QueryClientProvider client={queryClient}>
      <BrowserRouter>
        <Routes>
          <Route element={<MainLayout />}>
            <Route path="/" element={<DashboardPage />} />
            <Route path="/chat" element={<ChatPage />} />
            <Route path="/content" element={<ContentPage />} />
            <Route path="/ads" element={<AdsPage />} />
            <Route path="/reports" element={<ReportsPage />} />
            <Route path="/knowledge" element={<KnowledgePage />} />
            <Route path="/skills" element={<SkillsPage />} />
            <Route path="/settings" element={<SettingsPage />} />
          </Route>
        </Routes>
      </BrowserRouter>
    </QueryClientProvider>
  )
}

export default App
