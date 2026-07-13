import { useState, useEffect } from 'react'
import { motion } from 'framer-motion'
import { Sun, Moon, Bell, Shield, User, Lock } from 'lucide-react'
import { Card, Button } from '@/components/ui'
import { useTheme } from '@/contexts/ThemeContext'
import { useAuth } from '@/contexts/AuthContext'
import { userApi } from '@/services/api'
import toast from 'react-hot-toast'

export function Settings() {
  const { theme, toggleTheme } = useTheme()
  const { user, setUser } = useAuth()
  const [notifications, setNotifications] = useState(true)
  const [fullName, setFullName] = useState('')
  const [email] = useState(user?.email || '')
  const [isSaving, setIsSaving] = useState(false)
  const [showPasswordForm, setShowPasswordForm] = useState(false)
  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [isChangingPassword, setIsChangingPassword] = useState(false)

  useEffect(() => {
    if (user) setFullName(user.full_name)
  }, [user])

  const handleSaveProfile = async () => {
    if (!fullName.trim()) return
    setIsSaving(true)
    try {
      const { data } = await userApi.updateProfile({ full_name: fullName })
      setUser(data)
      toast.success('Profile updated')
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Failed to update profile')
    } finally {
      setIsSaving(false)
    }
  }

  const handleChangePassword = async () => {
    if (!currentPassword || !newPassword) {
      toast.error('Fill in both password fields')
      return
    }
    if (newPassword.length < 8) {
      toast.error('New password must be at least 8 characters')
      return
    }
    setIsChangingPassword(true)
    try {
      await userApi.changePassword({ current_password: currentPassword, new_password: newPassword })
      toast.success('Password changed successfully')
      setShowPasswordForm(false)
      setCurrentPassword('')
      setNewPassword('')
    } catch (err: any) {
      toast.error(err?.response?.data?.detail || 'Failed to change password')
    } finally {
      setIsChangingPassword(false)
    }
  }

  const sections = [
    {
      icon: Sun,
      title: 'Appearance',
      desc: 'Customize how TemplateMind looks',
      content: (
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-lg bg-[var(--bg-tertiary)] flex items-center justify-center">
              {theme === 'dark' ? <Moon size={18} /> : <Sun size={18} />}
            </div>
            <div>
              <p className="text-sm font-medium text-[var(--text-primary)]">{theme === 'dark' ? 'Dark Mode' : 'Light Mode'}</p>
              <p className="text-xs text-[var(--text-tertiary)]">Toggle between dark and light themes</p>
            </div>
          </div>
          <button
            onClick={toggleTheme}
            className={`relative w-12 h-6 rounded-full transition-colors ${
              theme === 'dark' ? 'bg-[var(--accent)]' : 'bg-[var(--border)]'
            }`}
          >
            <div className={`absolute top-0.5 w-5 h-5 rounded-full bg-white shadow-sm transition-transform ${
              theme === 'dark' ? 'translate-x-6' : 'translate-x-0.5'
            }`} />
          </button>
        </div>
      ),
    },
    {
      icon: Bell,
      title: 'Notifications',
      desc: 'Manage your notification preferences',
      content: (
        <div className="flex items-center justify-between">
          <div>
            <p className="text-sm font-medium text-[var(--text-primary)]">Email Notifications</p>
            <p className="text-xs text-[var(--text-tertiary)]">Receive updates about your documents</p>
          </div>
          <button
            onClick={() => setNotifications(!notifications)}
            className={`relative w-12 h-6 rounded-full transition-colors ${
              notifications ? 'bg-[var(--accent)]' : 'bg-[var(--border)]'
            }`}
          >
            <div className={`absolute top-0.5 w-5 h-5 rounded-full bg-white shadow-sm transition-transform ${
              notifications ? 'translate-x-6' : 'translate-x-0.5'
            }`} />
          </button>
        </div>
      ),
    },
    {
      icon: Shield,
      title: 'Privacy & Security',
      desc: 'Manage your account security',
      content: (
        <div className="space-y-3">
          <p className="text-sm text-[var(--text-secondary)]">
            Your documents are processed securely. We do not share your data with third parties.
          </p>
          {!showPasswordForm ? (
            <Button variant="secondary" size="sm" onClick={() => setShowPasswordForm(true)}>
              <Lock size={14} />
              Change Password
            </Button>
          ) : (
            <div className="space-y-2 p-3 rounded-lg bg-[var(--bg-secondary)] border">
              <input
                type="password"
                placeholder="Current password"
                className="input-field text-sm"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
              />
              <input
                type="password"
                placeholder="New password (min 8 chars)"
                className="input-field text-sm"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
              />
              <div className="flex gap-2">
                <Button size="sm" onClick={handleChangePassword} isLoading={isChangingPassword}>
                  Update Password
                </Button>
                <Button variant="ghost" size="sm" onClick={() => setShowPasswordForm(false)}>
                  Cancel
                </Button>
              </div>
            </div>
          )}
        </div>
      ),
    },
    {
      icon: User,
      title: 'Profile',
      desc: 'Update your personal information',
      content: (
        <div className="space-y-3">
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Full Name</label>
              <input
                className="input-field text-sm"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
            </div>
            <div>
              <label className="block text-xs font-medium text-[var(--text-secondary)] mb-1">Email</label>
              <input className="input-field text-sm" value={email} disabled />
            </div>
          </div>
          <Button size="sm" onClick={handleSaveProfile} isLoading={isSaving}>
            Save Changes
          </Button>
        </div>
      ),
    },
  ]

  return (
    <div className="max-w-3xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold text-[var(--text-primary)]">Settings</h1>
        <p className="text-[var(--text-secondary)] mt-1">Manage your account and preferences</p>
      </div>

      <div className="space-y-4">
        {sections.map((section, i) => (
          <motion.div
            key={i}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.05 }}
          >
            <Card>
              <div className="flex items-start gap-4">
                <div className="w-10 h-10 rounded-lg bg-[var(--bg-tertiary)] flex items-center justify-center shrink-0">
                  <section.icon size={20} className="text-[var(--accent)]" />
                </div>
                <div className="flex-1">
                  <h3 className="font-medium text-[var(--text-primary)]">{section.title}</h3>
                  <p className="text-sm text-[var(--text-secondary)] mb-4">{section.desc}</p>
                  {section.content}
                </div>
              </div>
            </Card>
          </motion.div>
        ))}
      </div>
    </div>
  )
}
