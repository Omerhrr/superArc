export const useAuth = () => {
  const user = useState<any>("auth_user", () => null)
  const loading = useState<boolean>("auth_loading", () => true)

  const init = async () => {
    if (!import.meta.client) return
    const token = localStorage.getItem("superarc_token")
    if (!token) {
      loading.value = false
      return
    }
    try {
      const data = await api("/auth/me", { token })
      user.value = data.user
    } catch {
      localStorage.removeItem("superarc_token")
      user.value = null
    }
    loading.value = false
  }

  const login = async (email: string, password: string) => {
    const data = await api("/auth/login", { method: "POST", body: { email, password } })
    localStorage.setItem("superarc_token", data.token)
    user.value = data.user
    return data.user
  }

  const register = async (payload: any) => {
    const data = await api("/auth/register", { method: "POST", body: payload })
    localStorage.setItem("superarc_token", data.token)
    user.value = data.user
    return data.user
  }

  // Wallet connect: ask the injected provider (MetaMask/Rabby) for an account,
  // get a nonce + message from the backend, sign it, and let the backend
  // recover the signer to authenticate. Falls back to a demo wallet when no
  // extension is available.
  const walletConnect = async () => {
    if (!import.meta.client) return
    const eth = (window as any).ethereum
    if (!eth) {
      throw new Error("No wallet extension found. Install MetaMask, or use the demo wallet below.")
    }
    const accounts: string[] = await eth.request({ method: "eth_requestAccounts" })
    const address = accounts[0]
    const { nonce, message } = await api("/auth/wallet/nonce", {
      method: "POST",
      body: { address },
    })
    const signature: string = await eth.request({
      method: "personal_sign",
      params: [message, address],
    })
    const data = await api("/auth/wallet/verify", {
      method: "POST",
      body: { address, signature, nonce },
    })
    localStorage.setItem("superarc_token", data.token)
    user.value = data.user
    return data.user
  }

  const logout = () => {
    if (import.meta.client) localStorage.removeItem("superarc_token")
    user.value = null
    navigateTo("/")
  }

  return { user, loading, init, login, register, walletConnect, logout }
}
