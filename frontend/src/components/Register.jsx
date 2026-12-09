import React, { useState } from 'react'
import axios from 'axios'
import { Link, useNavigate } from 'react-router-dom'
import { API_URL } from '../config/api'
import AuthLayout from './AuthLayout'
import { Spinner } from './ui'

const FIELDS = {
  first_name: { label: 'Nombre', autoComplete: 'given-name' },
  last_name: { label: 'Apellido', autoComplete: 'family-name' },
  username: { label: 'Usuario', autoComplete: 'username' },
  email: { label: 'Email', type: 'email', autoComplete: 'email' },
  password: { label: 'Contraseña', type: 'password', autoComplete: 'new-password', hint: 'Entre 6 y 72 caracteres' },
  confirmPassword: { label: 'Repetí la contraseña', type: 'password', autoComplete: 'new-password' },
}

function Register() {
  const [formData, setFormData] = useState({
    username: '',
    email: '',
    password: '',
    confirmPassword: '',
    first_name: '',
    last_name: '',
  })
  const [error, setError] = useState(null)
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  const handleChange = (e) => setFormData({ ...formData, [e.target.name]: e.target.value })

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)

    if (formData.password.length < 6 || formData.password.length > 72) {
      setError('La contraseña tiene que tener entre 6 y 72 caracteres.')
      return
    }
    if (formData.password !== formData.confirmPassword) {
      setError('Las contraseñas no coinciden.')
      return
    }

    setLoading(true)
    try {
      const { confirmPassword, ...data } = formData
      await axios.post(`${API_URL}/auth/register`, data)
      navigate('/login', { state: { message: 'Tu cuenta está lista. Ingresá con tu usuario y contraseña.' } })
    } catch (err) {
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'No pudimos crear la cuenta. Revisá tu conexión e intentá de nuevo.')
    } finally {
      setLoading(false)
    }
  }

  const field = (name) => {
    const { label, type = 'text', autoComplete, hint } = FIELDS[name]
    return (
      <div className="input-group">
        <label htmlFor={name}>{label}</label>
        <input
          type={type}
          id={name}
          name={name}
          value={formData[name]}
          onChange={handleChange}
          autoComplete={autoComplete}
          aria-describedby={hint ? `${name}-hint` : undefined}
          required
        />
        {hint && <span id={`${name}-hint`} className="input-hint">{hint}</span>}
      </div>
    )
  }

  return (
    <AuthLayout
      title="Creá tu cuenta"
      subtitle="Tarda menos que hervir agua."
      footer={<>¿Ya tenés cuenta? <Link to="/login">Ingresá</Link></>}
    >
      <form className="auth-form" onSubmit={handleSubmit}>
        {error && <div className="alert" role="alert">{error}</div>}

        <div className="input-row">
          {field('first_name')}
          {field('last_name')}
        </div>
        {field('username')}
        {field('email')}
        <div className="input-row">
          {field('password')}
          {field('confirmPassword')}
        </div>

        <button type="submit" disabled={loading} className="btn btn-primary btn-block">
          {loading && <Spinner />}
          {loading ? 'Creando cuenta…' : 'Crear cuenta'}
        </button>
      </form>
    </AuthLayout>
  )
}

export default Register
