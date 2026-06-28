import { useRepoStore } from '@/store/repoStore'
import { Activity, FileText, Code2, Waypoints, ShieldCheck, AlertTriangle } from 'lucide-react'

export function MetricsOverview() {
  const { metrics, graphData } = useRepoStore()

  if (!metrics || !graphData) return null

  const healthScore = graphData.health_score ?? 100
  let healthColor = "text-success"
  let HealthIcon = ShieldCheck
  if (healthScore < 50) {
    healthColor = "text-danger"
    HealthIcon = AlertTriangle
  } else if (healthScore < 80) {
    healthColor = "text-warning"
    HealthIcon = Activity
  }

  return (
    <div className="h-24 border-b border-border bg-surface flex items-center px-6 shrink-0 space-x-6 overflow-x-auto hide-scrollbar z-10">
      
      {/* Health Score */}
      <div className="flex items-center space-x-4 pr-6 border-r border-border min-w-max">
        <div className={`p-3 rounded-xl bg-background ${healthColor} border border-border shadow-inner`}>
          <HealthIcon className="w-6 h-6" />
        </div>
        <div>
          <div className="text-xs text-muted font-medium uppercase tracking-wider">Health Score</div>
          <div className="flex items-baseline space-x-1">
            <span className={`text-2xl font-bold ${healthColor}`}>{healthScore}</span>
            <span className="text-sm text-muted">/100</span>
          </div>
        </div>
      </div>

      {/* Files & Lines */}
      <div className="flex items-center space-x-8 px-6 border-r border-border min-w-max">
        <div className="flex items-center space-x-3">
          <FileText className="w-5 h-5 text-muted" />
          <div>
            <div className="text-xs text-muted font-medium uppercase tracking-wider">Total Files</div>
            <div className="text-lg font-semibold">{metrics.total_files}</div>
          </div>
        </div>
        <div className="flex items-center space-x-3">
          <Code2 className="w-5 h-5 text-muted" />
          <div>
            <div className="text-xs text-muted font-medium uppercase tracking-wider">Total LOC</div>
            <div className="text-lg font-semibold">{metrics.total_loc.toLocaleString()}</div>
          </div>
        </div>
      </div>

      {/* Complexity & Dependencies */}
      <div className="flex items-center space-x-8 px-6 min-w-max">
        <div className="flex items-center space-x-3">
          <Activity className="w-5 h-5 text-muted" />
          <div>
            <div className="text-xs text-muted font-medium uppercase tracking-wider">Avg Complexity</div>
            <div className="text-lg font-semibold">{metrics.avg_complexity}</div>
          </div>
        </div>
        <div className="flex items-center space-x-3">
          <Waypoints className="w-5 h-5 text-muted" />
          <div>
            <div className="text-xs text-muted font-medium uppercase tracking-wider">Dependencies</div>
            <div className="text-lg font-semibold">{metrics.total_dependencies}</div>
          </div>
        </div>
      </div>

    </div>
  )
}
