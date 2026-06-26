import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export function formatBytes(bytes: number, decimals = 2) {
  if (!+bytes) return '0 Bytes'
  const k = 1024
  const dm = decimals < 0 ? 0 : decimals
  const sizes = ['Bytes', 'KB', 'MB', 'GB', 'TB', 'PB', 'EB', 'ZB', 'YB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(dm))} ${sizes[i]}`
}

export function getComplexityColor(score: number): string {
  if (score < 10) return 'text-node-low'
  if (score < 25) return 'text-node-medium'
  return 'text-node-high'
}

export function getComplexityBgColor(score: number): string {
  if (score < 10) return 'bg-node-low/20 text-node-low border-node-low/30'
  if (score < 25) return 'bg-node-medium/20 text-node-medium border-node-medium/30'
  return 'bg-node-high/20 text-node-high border-node-high/30'
}
