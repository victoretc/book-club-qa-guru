import { computed, shallowRef } from 'vue'

import {
  AuthFlowError,
  AuthRedirectError,
  beginEmailLogin,
  beginPasswordLogin,
  finishLogin,
  registerAccount,
  submitMfaCode,
  type FlowChallenge,
} from '@/api/authentik'

export type AuthStep = 'credentials' | 'mfa' | 'email-sent'
export type AuthMethod = 'password' | 'email'

export interface RegisterPayload {
  username: string
  password: string
}

function errorText(error: unknown): string {
  if (error instanceof AuthFlowError) return error.message
  if (error instanceof Error) return error.message
  return 'Не удалось выполнить вход. Попробуйте ещё раз.'
}

export function useAuthFlow() {
  const pending = shallowRef(false)
  const error = shallowRef<string | null>(null)
  const step = shallowRef<AuthStep>('credentials')
  const method = shallowRef<AuthMethod>('password')
  const authorizeUrl = shallowRef('')
  const mfaChallenge = shallowRef<FlowChallenge | null>(null)
  const verificationSent = shallowRef(false)
  const pendingEmail = shallowRef('')

  const needsMfa = computed(() => step.value === 'mfa')
  const emailSent = computed(() => step.value === 'email-sent')

  async function run<T>(task: () => Promise<T>): Promise<T | null> {
    pending.value = true
    error.value = null
    try {
      return await task()
    } catch (reason) {
      if (reason instanceof AuthRedirectError) return null
      error.value = errorText(reason)
      return null
    } finally {
      pending.value = false
    }
  }

  async function finish(url: string): Promise<void> {
    await run(async () => {
      await finishLogin(url)
      return true
    })
  }

  async function login(identifier: string, password: string): Promise<void> {
    const result = await run(() => beginPasswordLogin(identifier, password))
    if (!result) return

    authorizeUrl.value = result.authorizeUrl

    if (result.challenge?.component === 'ak-stage-authenticator-validate') {
      mfaChallenge.value = result.challenge
      step.value = 'mfa'
      return
    }

    await finish(result.authorizeUrl)
  }

  async function submitMfa(code: string): Promise<void> {
    const result = await run(() => submitMfaCode(authorizeUrl.value, code))
    if (!result) return

    if (result.challenge?.component === 'ak-stage-authenticator-validate') {
      mfaChallenge.value = result.challenge
      error.value = 'Код не подошёл. Попробуйте ещё раз.'
      return
    }

    await finish(result.authorizeUrl)
  }

  async function register(payload: RegisterPayload): Promise<void> {
    const result = await run(() =>
      registerAccount({
        username: payload.username,
        password: payload.password,
      }),
    )
    if (!result) return

    if (result.verificationSent) {
      pendingEmail.value = payload.username
      verificationSent.value = true
      return
    }

    await finish(result.authorizeUrl)
  }

  async function sendEmail(email: string): Promise<void> {
    const sent = await run(async () => {
      await beginEmailLogin(email)
      return true
    })
    if (!sent) return
    step.value = 'email-sent'
  }

  function setMethod(next: AuthMethod): void {
    method.value = next
    error.value = null
  }

  function backToCredentials(): void {
    step.value = 'credentials'
    error.value = null
    mfaChallenge.value = null
  }

  function reset(): void {
    step.value = 'credentials'
    method.value = 'password'
    error.value = null
    authorizeUrl.value = ''
    mfaChallenge.value = null
    verificationSent.value = false
    pendingEmail.value = ''
  }

  return {
    pending,
    error,
    step,
    method,
    needsMfa,
    emailSent,
    mfaChallenge,
    verificationSent,
    pendingEmail,
    login,
    submitMfa,
    register,
    sendEmail,
    setMethod,
    backToCredentials,
    reset,
  }
}
