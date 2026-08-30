/// <reference types="vite/client" />

interface ImportMetaEnv {
  /** Base URL of the agent backend, e.g. http://localhost:8001 */
  readonly VITE_API_BASE_URL?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
