// 统一使用相对路径，开发环境走 Vite proxy（/api -> :8000），生产环境走反向代理
const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

export async function fetchApi<T>(
  path: string,
  options: RequestInit = {}
): Promise<T> {
  const url = `${API_BASE}${path}`

  // 仅在非 FormData 时设置 JSON Content-Type；
  // FormData 必须由浏览器自动生成带 boundary 的 multipart 头，手动设置会破坏上传。
  const isFormData = options.body instanceof FormData
  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string>),
  }
  if (!isFormData && !headers['Content-Type']) {
    headers['Content-Type'] = 'application/json'
  }

  const response = await fetch(url, {
    ...options,
    headers,
  })

  if (!response.ok) {
    throw new Error(`API Error: ${response.status}`)
  }

  // 204 / 空响应无 body，避免 json() 解析抛错
  if (response.status === 204 || response.headers.get('content-length') === '0') {
    return undefined as T
  }

  return response.json()
}

export const api = {
  get: <T>(path: string) => fetchApi<T>(path, { method: 'GET' }),
  post: <T>(path: string, data?: any) =>
    fetchApi<T>(path, {
      method: 'POST',
      body: data === undefined ? undefined : JSON.stringify(data),
    }),
  put: <T>(path: string, data: any) =>
    fetchApi<T>(path, { method: 'PUT', body: JSON.stringify(data) }),
  delete: <T>(path: string) => fetchApi<T>(path, { method: 'DELETE' }),
  upload: <T>(path: string, formData: FormData) =>
    fetchApi<T>(path, { method: 'POST', body: formData }),
}
