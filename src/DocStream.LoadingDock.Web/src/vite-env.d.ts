/// <reference types="vite/client" />

interface ImportMetaEnv {
  readonly VITE_API_URL: string;
  readonly VITE_EDGE_URL: string;
}

interface ImportMeta {
  readonly env: ImportMetaEnv;
}
