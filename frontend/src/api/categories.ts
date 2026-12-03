import { apiRequest } from './client'
import type { Category } from '@/types/api'

export function listCategories(signal?: AbortSignal): Promise<Category[]> {
  return apiRequest<Category[]>('/categories', {}, signal)
}
