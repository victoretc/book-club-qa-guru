export interface Category {
  slug: string
  name: string
  position: number
}

export interface User {
  id: number
  email: string
  username: string
  name: string
  avatar_url: string | null
  is_active: boolean
  created_at: string
  last_login_at: string | null
}

export type UserUpdatePayload = Partial<Pick<User, 'username' | 'name' | 'email'>>

export interface Club {
  slug: string
  title: string
  club_type: string
  categories: string[]
  book_title: string
  book_authors: string
  publication_year: number
  description: string
  telegram_chat_link: string | null
  members_count: number
  member_names: string[]
  is_member: boolean
  created_at: string
}

export interface Page<T> {
  items: T[]
  total: number
  page: number
  size: number
  pages: number
}

export interface ClubCreatePayload {
  title: string
  club_type: 'book'
  categories: string[]
  book_title: string
  book_authors: string
  publication_year: number
  description: string
  telegram_chat_link: string | null
}

export interface Review {
  id: number
  club_id: number
  user_id: number
  reviewer_name: string
  reviewer_avatar_url: string | null
  rating: number
  read_pages: number
  text: string
  created_at: string
  updated_at: string | null
}

export interface ReviewPayload {
  rating: number
  read_pages: number
  text: string
}

export type ReviewUpdatePayload = Partial<ReviewPayload>
