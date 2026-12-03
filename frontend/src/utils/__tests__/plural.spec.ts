import { describe, expect, it } from 'vitest'

import { membersLabel, membersVerb, pluralRu } from '@/utils/plural'

describe('pluralRu', () => {
  it('uses the singular form for 1 and 21', () => {
    expect(pluralRu(1, ['участник', 'участника', 'участников'])).toBe('участник')
    expect(pluralRu(21, ['участник', 'участника', 'участников'])).toBe('участник')
  })

  it('uses the few form for 2-4 and 22-24', () => {
    expect(pluralRu(2, ['участник', 'участника', 'участников'])).toBe('участника')
    expect(pluralRu(24, ['участник', 'участника', 'участников'])).toBe('участника')
  })

  it('uses the many form for 0, 5-20 and 11-14', () => {
    expect(pluralRu(0, ['участник', 'участника', 'участников'])).toBe('участников')
    expect(pluralRu(11, ['участник', 'участника', 'участников'])).toBe('участников')
    expect(pluralRu(25, ['участник', 'участника', 'участников'])).toBe('участников')
  })
})

describe('membersLabel', () => {
  it('picks the member forms', () => {
    expect(membersLabel(1)).toBe('участник')
    expect(membersLabel(3)).toBe('участника')
    expect(membersLabel(12)).toBe('участников')
  })
})

describe('membersVerb', () => {
  it('agrees with the count', () => {
    expect(membersVerb(1)).toBe('читает')
    expect(membersVerb(0)).toBe('читают')
  })
})
