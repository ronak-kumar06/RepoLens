export const SUPPORTED_EXTENSIONS = [
  '.py',
  '.js', '.jsx',
  '.ts', '.tsx',
  '.c', '.h',
  '.cpp', '.cc', '.cxx', '.hpp', '.hxx',
] as const

export const IGNORED_DIRS = [
  'node_modules',
  '.git',
  'dist',
  'build',
  '__pycache__',
  '.next',
  'venv',
  '.venv',
  'env',
  '.env',
  'coverage',
  '.pytest_cache',
  '.mypy_cache',
  'target',
  'out',
  '.turbo',
  '.cache',
  'vendor',
  'third_party',
  'bower_components',
] as const

export const COMPLEXITY_THRESHOLDS = {
  LOW: 10,
  MEDIUM: 25,
} as const

export const API_DEFAULTS = {
  FRONTEND_PORT: 3000,
  BACKEND_PORT: 8000,
} as const
