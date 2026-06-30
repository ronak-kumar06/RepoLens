"use client"

import { useState } from "react"
import { useRouter } from "next/navigation"
import { Search, FolderGit2, Activity, Brain } from "lucide-react"
import { Button } from "@/components/ui/Button"
import { useRepoStore } from "@/store/repoStore"

export default function Home() {
  const [path, setPath] = useState("")
  const router = useRouter()
  const { analyzeRepo, isAnalyzing, error } = useRepoStore()

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!path.trim()) return

    await analyzeRepo(path.trim())
    
    // If we didn't hit an error in the store, redirect to dashboard
    if (!useRepoStore.getState().error) {
      router.push("/dashboard")
    }
  }

  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-6 lg:p-24 bg-background relative overflow-hidden">
      {/* Background decoration */}
      <div className="absolute inset-0 bg-gradient-mesh opacity-50 pointer-events-none" />
      <div className="absolute -top-40 -right-40 w-96 h-96 bg-accent rounded-full blur-[128px] opacity-20 pointer-events-none" />
      <div className="absolute -bottom-40 -left-40 w-96 h-96 bg-accent rounded-full blur-[128px] opacity-20 pointer-events-none" />

      <div className="z-10 max-w-3xl w-full flex flex-col items-center text-center space-y-8 animate-fade-in">
        
        {/* Logo / Header */}
        <div className="flex flex-col items-center space-y-4">
          <div className="p-4 bg-surface-2 rounded-2xl shadow-xl shadow-accent-glow ring-1 ring-border">
            <FolderGit2 className="w-12 h-12 text-accent animate-bounce-subtle" />
          </div>
          <h1 className="text-4xl lg:text-6xl font-extrabold tracking-tight text-transparent bg-clip-text bg-gradient-to-br from-white to-muted">
            RepoLens
          </h1>
          <p className="text-lg lg:text-xl text-muted max-w-2xl">
            Transform any local repository into an interactive visual knowledge graph. Understand architecture, dependencies, and code health instantly.
          </p>
        </div>

        {/* Input Form */}
        <form onSubmit={handleAnalyze} className="w-full max-w-xl space-y-4 pt-8">
          <div className="relative flex items-center group">
            <div className="absolute left-4 text-muted group-focus-within:text-accent transition-colors">
              <Search className="w-5 h-5" />
            </div>
            <input
              type="text"
              value={path}
              onChange={(e) => setPath(e.target.value)}
              placeholder="Local path or GitHub URL (e.g. https://github.com/user/repo)"
              className="w-full h-14 pl-12 pr-4 rounded-xl bg-surface border border-border text-foreground placeholder:text-muted/60 focus:outline-none focus:ring-2 focus:ring-accent focus:border-transparent transition-all shadow-lg"
              required
            />
          </div>
          
          {error && (
            <p className="text-danger text-sm animate-fade-in bg-danger/10 border border-danger/20 py-2 px-4 rounded-lg">
              {error}
            </p>
          )}

          <Button 
            type="submit" 
            disabled={!path.trim() || isAnalyzing}
            className="w-full h-12 text-lg font-semibold rounded-xl"
          >
            {isAnalyzing ? (
              <span className="flex items-center space-x-2">
                <Search className="w-5 h-5 animate-spin-slow" />
                <span>Analyzing Repository...</span>
              </span>
            ) : (
              "Analyze Repository"
            )}
          </Button>
        </form>

        {/* Features Row */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 pt-16 w-full">
          {[
            { icon: FolderGit2, title: "Dependency Graph", desc: "Interactive visualization of module relationships and cycles" },
            { icon: Activity, title: "Health Metrics", desc: "LOC, cyclomatic complexity, and hotspots at a glance" },
            { icon: Brain, title: "AI Explanations", desc: "Gemini-powered file summaries and architecture insights" }
          ].map((feature, i) => (
            <div key={i} className="glass-card p-6 rounded-2xl flex flex-col items-center text-center space-y-3">
              <div className="p-3 rounded-xl bg-accent/10 text-accent">
                <feature.icon className="w-6 h-6" />
              </div>
              <h3 className="font-semibold text-foreground">{feature.title}</h3>
              <p className="text-sm text-muted">{feature.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </main>
  )
}
