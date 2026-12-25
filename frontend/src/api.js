const URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'
let access = null
export async function api(path, method = 'GET', body, retry = true) {
  const res = await fetch(URL + path, {
    method, credentials: 'include', body: body && JSON.stringify(body),
    headers: { 'Content-Type': 'application/json', ...(access && { Authorization: `Bearer ${access}` }) }
  })
  if (res.status === 401 && retry && !path.startsWith('/api/auth')) {
    await api('/api/auth/refresh', 'POST')
    return api(path, method, body, false)
  }
  const data = await res.json()
  if (!res.ok) throw new Error(typeof data.detail === 'string' ? data.detail : 'Проверьте введённые данные')
  if (data.access_token) access = data.access_token
  if (path.endsWith('logout')) access = null
  return data
}
