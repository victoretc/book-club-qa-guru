import { apiRequest } from './client'
import type { Club, ClubCreatePayload, Page } from '@/types/api'

interface ListClubsOptions {
  category?: string | null
  query?: string
  participating?: boolean
}

export function listClubs(
  { category, query, participating }: ListClubsOptions,
  signal?: AbortSignal,
): Promise<Page<Club>> {
  const params = new URLSearchParams({ size: '100' })
  if (category) params.set('category', category)
  if (query) params.set('q', query)
  if (participating) params.set('participating', 'true')
  return apiRequest<Page<Club>>(`/clubs?${params.toString()}`, {}, signal)
}

export function getClub(slug: string, signal?: AbortSignal): Promise<Club> {
  return apiRequest<Club>(`/clubs/${encodeURIComponent(slug)}`, {}, signal)
}

export function joinClub(slug: string): Promise<Club> {
  return apiRequest<Club>(`/clubs/${encodeURIComponent(slug)}/join`, { method: 'POST' })
}

export function leaveClub(slug: string): Promise<Club> {
  return apiRequest<Club>(`/clubs/${encodeURIComponent(slug)}/join`, { method: 'DELETE' })
}

export function createClub(payload: ClubCreatePayload): Promise<Club> {
  return apiRequest<Club>('/clubs', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
}
