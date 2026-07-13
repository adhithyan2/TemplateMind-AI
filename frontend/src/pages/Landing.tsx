import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'
import {
  Brain,
  Upload,
  Edit3,
  Download,
  FileText,
  Shield,
  Zap,
  Layout,
  Sparkles,
  ArrowRight,
  CheckCircle,
} from 'lucide-react'
import { Button } from '@/components/ui'

const steps = [
  { icon: Upload, title: 'Upload PDF', desc: 'Upload any editable PDF template' },
  { icon: Brain, title: 'AI Understands', desc: 'Detects structure, fonts, colors & layout' },
  { icon: Edit3, title: 'Edit Content', desc: 'Modify text with AI assistance' },
  { icon: Download, title: 'Download', desc: 'Get professionally formatted PDF' },
]

const features = [
  { icon: Layout, title: 'Preserve Design', desc: 'Fonts, colors, spacing, and layout stay intact' },
  { icon: Sparkles, title: 'AI-Powered Editing', desc: 'Rewrite, summarize, or change tone with AI' },
  { icon: FileText, title: 'Smart Tables', desc: 'Edit table cells without breaking structure' },
  { icon: Shield, title: 'Overflow Handling', desc: 'Automatic text wrapping and spacing' },
  { icon: Zap, title: 'Image Replacement', desc: 'Replace logos and images seamlessly' },
  { icon: CheckCircle, title: 'Export Quality', desc: 'Production-ready PDF output' },
]

export function Landing() {
  return (
    <div className="min-h-screen bg-[var(--bg-primary)]">
      <header className="border-b bg-[var(--card-bg)]/80 backdrop-blur-xl fixed top-0 left-0 right-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-lg bg-[var(--accent)] flex items-center justify-center">
              <Brain size={18} className="text-white" />
            </div>
            <span className="font-bold text-lg">TemplateMind AI</span>
          </div>
          <div className="flex items-center gap-3">
            <Link to="/login">
              <Button variant="ghost">Sign In</Button>
            </Link>
            <Link to="/signup">
              <Button>Get Started</Button>
            </Link>
          </div>
        </div>
      </header>

      <section className="pt-32 pb-20 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <motion.div
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
          >
            <span className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-[var(--accent)]/10 text-[var(--accent)] text-sm font-medium mb-6">
              <Sparkles size={14} />
              AI-Powered Document Editing
            </span>
            <h1 className="text-5xl sm:text-6xl lg:text-7xl font-bold tracking-tight text-[var(--text-primary)] mb-6">
              Transform Content,
              <br />
              <span className="text-[var(--accent)]">Preserve Design.</span>
            </h1>
            <p className="text-xl text-[var(--text-secondary)] max-w-2xl mx-auto mb-10 leading-relaxed">
              The first AI editor that understands your PDF templates and lets you modify only the content 
              while keeping every pixel of the original design intact.
            </p>
            <div className="flex items-center justify-center gap-4">
              <Link to="/signup">
                <Button size="lg">
                  Start Free
                  <ArrowRight size={18} />
                </Button>
              </Link>
              <Link to="/login">
                <Button variant="secondary" size="lg">
                  Watch Demo
                </Button>
              </Link>
            </div>
          </motion.div>
        </div>
      </section>

      <section className="py-20 px-4 bg-[var(--bg-secondary)]">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-[var(--text-primary)] mb-3">How It Works</h2>
            <p className="text-[var(--text-secondary)] max-w-xl mx-auto">
              Four simple steps from upload to professionally formatted document
            </p>
          </div>
          <div className="grid md:grid-cols-4 gap-6">
            {steps.map((step, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.1 }}
                className="card p-6 text-center"
              >
                <div className="w-12 h-12 rounded-xl bg-[var(--accent)]/10 flex items-center justify-center mx-auto mb-4">
                  <step.icon size={24} className="text-[var(--accent)]" />
                </div>
                <div className="text-sm font-bold text-[var(--accent)] mb-2">Step {i + 1}</div>
                <h3 className="font-semibold text-[var(--text-primary)] mb-1">{step.title}</h3>
                <p className="text-sm text-[var(--text-secondary)]">{step.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20 px-4">
        <div className="max-w-6xl mx-auto">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-[var(--text-primary)] mb-3">Why TemplateMind AI?</h2>
            <p className="text-[var(--text-secondary)] max-w-xl mx-auto">
              Unlike ChatGPT, Canva, or PDF editors — we preserve your document's design
            </p>
          </div>
          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, i) => (
              <motion.div
                key={i}
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ delay: i * 0.05 }}
                className="card-hover p-6"
              >
                <div className="w-10 h-10 rounded-lg bg-[var(--accent)]/10 flex items-center justify-center mb-4">
                  <feature.icon size={20} className="text-[var(--accent)]" />
                </div>
                <h3 className="font-semibold text-[var(--text-primary)] mb-2">{feature.title}</h3>
                <p className="text-sm text-[var(--text-secondary)]">{feature.desc}</p>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      <section className="py-20 px-4 bg-gradient-to-br from-[var(--accent)] to-violet-800">
        <div className="max-w-4xl mx-auto text-center text-white">
          <h2 className="text-3xl sm:text-4xl font-bold mb-4">
            Ready to Transform Your Documents?
          </h2>
          <p className="text-lg text-white/80 mb-8 max-w-xl mx-auto">
            Join TemplateMind AI and never waste hours fixing formatting after editing documents again.
          </p>
          <Link to="/signup">
            <Button size="lg" className="bg-white text-[var(--accent)] hover:bg-white/90">
              Get Started Free
              <ArrowRight size={18} />
            </Button>
          </Link>
        </div>
      </section>

      <footer className="border-t py-8 px-4">
        <div className="max-w-6xl mx-auto flex items-center justify-between text-sm text-[var(--text-tertiary)]">
          <div className="flex items-center gap-2">
            <Brain size={16} className="text-[var(--accent)]" />
            <span>TemplateMind AI</span>
          </div>
          <p>&copy; 2024 TemplateMind AI. All rights reserved.</p>
        </div>
      </footer>
    </div>
  )
}
