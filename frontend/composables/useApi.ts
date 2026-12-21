// Tiny fetch wrapper: always relative URLs, attaches JWT, unwraps JSON.
export async function api(path: string, opts: { method?: string; body?: any; token?: string } = {}) {
  const headers: Record<string, string> = { "Content-Type": "application/json" }
  const token = opts.token || (import.meta.client ? localStorage.getItem("superarc_token") : null)
  if (token) headers["Authorization"] = `Bearer ${token}`
  const res = await $fetch.raw(`/api${path}`, {
    method: opts.method || "GET",
    headers,
    body: opts.body ? JSON.stringify(opts.body) : undefined,
  })
  const data = res._data
  if (res.status >= 400) {
    const msg = (data && (data.detail || data.message)) || `Request failed (${res.status})`
    throw new Error(msg)
  }
  return data
}
