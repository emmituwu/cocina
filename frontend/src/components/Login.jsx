import React, { useState } from 'react'
import axios from 'axios'
import { Link, useLocation, useNavigate } from 'react-router-dom'
import { API_URL } from '../config/api'
import AuthLayout from './AuthLayout'
import { Spinner } from './ui'

function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()
  // Mensaje que deja el registro al terminar ("Tu cuenta está lista…")
  const notice = useLocation().state?.message

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setLoading(true)

    try {
      const response = await axios.post(`${API_URL}/auth/login`, { username, password })
      localStorage.setItem('token', response.data.access_token)
      localStorage.setItem('user', JSON.stringify(response.data.user))
      navigate('/app')
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'No pudimos iniciar sesión. Revisá tu conexión e intentá de nuevo.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <AuthLayout
      title="Hola de nuevo"
      subtitle="Ingresá para seguir cocinando."
      footer={<>¿No tenés cuenta? <Link to="/register">Creala gratis</Link></>}
    >
      <form className="auth-form" onSubmit={handleSubmit}>
        {notice && !error && <div className="alert alert-success" role="status">{notice}</div>}
        {error && <div className="alert" role="alert">{error}</div>}

        <div className="input-group">
          <label htmlFor="username">Usuario</label>
          <input
            type="text"
            id="username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            autoComplete="username"
            required
          />
        </div>

        <div className="input-group">
          <label htmlFor="password">Contraseña</label>
          <input
            type="password"
            id="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            autoComplete="current-password"
            required
          />
        </div>

        <button type="submit" disabled={loading} className="btn btn-primary btn-block">
          {loading && <Spinner />}
          {loading ? 'Ingresando…' : 'Ingresar'}
        </button>
      </form>
    </AuthLayout>
  )
}

export default Login
