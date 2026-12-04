const FORMS = {
  member: ['участник', 'участника', 'участников'],
  review: ['отзыв', 'отзыва', 'отзывов'],
} as const

type PluralForms = readonly [one: string, few: string, many: string]

export function pluralRu(count: number, forms: PluralForms): string {
  const abs = Math.abs(Math.trunc(count))
  const mod10 = abs % 10
  const mod100 = abs % 100

  if (mod10 === 1 && mod100 !== 11) return forms[0]
  if (mod10 >= 2 && mod10 <= 4 && (mod100 < 10 || mod100 >= 20)) return forms[1]
  return forms[2]
}

export function membersLabel(count: number): string {
  return pluralRu(count, FORMS.member)
}

export function reviewsLabel(count: number): string {
  return pluralRu(count, FORMS.review)
}

export function membersVerb(count: number): string {
  return count === 1 ? 'читает' : 'читают'
}
