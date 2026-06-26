import { ReactNode } from "react"
import { FolderGit2 } from "lucide-react"
import Link from "next/link"

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-col h-screen overflow-hidden bg-background">
      {/* Top Navigation */}
      <header className="h-16 border-b border-border bg-surface flex items-center justify-between px-6 shrink-0 z-10">
        <Link href="/" className="flex items-center space-x-2 text-foreground hover:text-accent transition-colors">
          <FolderGit2 className="w-6 h-6 text-accent" />
          <span className="font-bold text-xl tracking-tight">RepoLens</span>
        </Link>
        <div className="flex items-center space-x-4">
          <span className="text-xs text-muted font-mono">v1.0.0</span>
        </div>
      </header>

      {/* Main Content Area */}
      <div className="flex-1 overflow-hidden relative">
        {children}
      </div>
    </div>
  )
}
