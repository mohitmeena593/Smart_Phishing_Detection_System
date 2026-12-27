/**
 * Application configuration loaded from Vite environment variables.
 *
 * Local development: reads from frontend/.env.development
 * Production build:  reads from frontend/.env.production (or Vercel dashboard)
 *
 * SECURITY: Never put backend secrets in VITE_* variables — they are
 * embedded in the client-side JavaScript bundle and visible to anyone.
 */

const rawBase = import.meta.env.VITE_API_BASE_URL as string | undefined;

function resolveApiBase(): string {
  // 1. If the env var is set and non-empty, use it (strip trailing slash)
  if (rawBase && rawBase.trim().length > 0) {
    return rawBase.trim().replace(/\/+$/, '');
  }

  // 2. In development mode, fall back to local backend
  if (import.meta.env.DEV) {
    return 'http://127.0.0.1:8000';
  }

  // 3. Production build without VITE_API_BASE_URL — this is a configuration error.
  //    Log a clear warning so the developer notices immediately.
  console.error(
    '[CONFIG] VITE_API_BASE_URL is not set. API calls will fail. ' +
    'Set this variable in your Vercel dashboard or in frontend/.env.production.'
  );
  return '';
}

/** Base URL for all API requests (without trailing slash, without /api/v1). */
export const API_BASE_URL = resolveApiBase();

/** Full API v1 prefix. */
export const API_V1 = `${API_BASE_URL}/api/v1`;
