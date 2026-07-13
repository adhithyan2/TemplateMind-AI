import { NavLink } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  LayoutDashboard,
  FileText,
  Layout,
  Bot,
  History,
  Settings,
  User,
  ChevronLeft,
  Brain,
} from 'lucide-react'
import { clsx } from 'clsx'

const navItems = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Home' },
  { to: '/dashboard/documents', icon: FileText, label: 'My Documents' },
  { to: '/dashboard/templates', icon: Layout, label: 'Templates' },
  { to: '/dashboard/ai-assistant', icon: Bot, label: 'AI Assistant' },
  { to: '/dashboard/history', icon: History, label: 'History' },
  { to: '/dashboard/settings', icon: Settings, label: 'Settings' },
  { to: '/dashboard/profile', icon: User, label: 'Profile' },
]

interface SidebarProps {
  isCollapsed: boolean
  onToggle: () => void
}

export function Sidebar({ isCollapsed, onToggle }: SidebarProps) {
  return (
    <motion.aside
      initial={false}
      animate={{ width: isCollapsed ? 72 : 260 }}
      className="fixed left-0 top-0 h-screen bg-[var(--card-bg)] border-r z-40 flex flex-col"
    >
      <div className={clsx(
        'flex items-center h-16 px-4 border-b',
        isCollapsed ? 'justify-center' : 'justify-between'
      )}>
        {!isCollapsed && (
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-[var(--accent)] flex items-center justify-center">
              <Brain size={18} className="text-white" />
            </div>
            <span className="font-bold text-base">TemplateMind</span>
          </div>
        )}
        <button
          onClick={onToggle}
          className="p-1.5 rounded-lg hover:bg-[var(--bg-tertiary)] transition-colors text-[var(--text-tertiary)]"
        >
          <ChevronLeft size={18} className={clsx('transition-transform', isCollapsed && 'rotate-180')} />
        </button>
      </div>

      <nav className="flex-1 py-4 px-2 space-y-1 overflow-y-auto scrollbar-hide">
        {navItems.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) => clsx(
              'flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all duration-200 group',
              isActive
                ? 'bg-[var(--accent)]/10 text-[var(--accent)] font-medium'
                : 'text-[var(--text-secondary)] hover:bg-[var(--bg-tertiary)] hover:text-[var(--text-primary)]',
              isCollapsed && 'justify-center px-2'
            )}
          >
            <item.icon size={20} />
            {!isCollapsed && <span className="text-sm">{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      {!isCollapsed && (
        <div className="p-4 border-t">
          <div className="flex items-center gap-3 px-3 py-2 rounded-lg bg-[var(--bg-secondary)]">
            <Brain size={16} className="text-[var(--accent)]" />
            <div className="flex-1 min-w-0">
              <p className="text-xs font-medium text-[var(--text-primary)]">AI Assistant</p>
              <p className="text-xs text-[var(--text-tertiary)]">Ready to help</p>
            </div>
            <div className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
          </div>
        </div>
      )}
    </motion.aside>
  )
}
