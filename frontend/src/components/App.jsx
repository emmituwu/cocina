import React, { useState, useEffect } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'
import { API_URL } from '../config/api'
import '../styles/App.css'

function App() {
  const [mealDescription, setMealDescription] = useState('')
  const [selectedFilters, setSelectedFilters] = useState([])
  const [recipe, setRecipe] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [user, setUser] = useState(null)
  const [saved, setSaved] = useState([])
  const [view, setView] = useState('recipe') // 'recipe' o 'saved'
  const [lastRequest, setLastRequest] = useState(null)
  const [saving, setSaving] = useState(false)
  const navigate = useNavigate()

  const authHeaders = () => ({ Authorization: `Bearer ${localStorage.getItem('token')}` })
  const errorText = (err, fallback) => {
    // detail puede venir como lista (errores de validación): solo se muestra si es texto
    const detail = err.response?.data?.detail
    return typeof detail === 'string' ? detail : fallback
  }

  const availableFilters = [
    'Comida Rápida',
    'Vegetariano',
    'Freidora de Aire',
    'Una Olla',
    'Sin Gluten',
    'Bajo en Calorías',
    '30 Minutos',
    'Postre'
  ]

  useEffect(() => {
    // Cargar información del usuario
    const userData = localStorage.getItem('user')
    if (userData) {
      setUser(JSON.parse(userData))
    }

    // Verificar token
    const token = localStorage.getItem('token')
    if (!token) {
      navigate('/login')
      return
    }

    // Verificar que el token sea válido
    axios.get(`${API_URL}/auth/me`, {
      headers: { Authorization: `Bearer ${token}` }
    }).then(() =>
      axios.get(`${API_URL}/recipes`, { headers: { Authorization: `Bearer ${token}` } })
    ).then((r) => setSaved(r.data)).catch(() => {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      navigate('/login')
    })
  }, [navigate])

  const handleLogout = () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    navigate('/login')
  }

  const toggleFilter = (filter) => {
    if (selectedFilters.includes(filter)) {
      setSelectedFilters(selectedFilters.filter(f => f !== filter))
    } else {
      setSelectedFilters([...selectedFilters, filter])
    }
  }

  const getRecipe = async (remix = false) => {
    if (!remix && !mealDescription.trim()) {
      setError('Por favor describe tu comida o ingredientes')
      return
    }

    if (!remix && mealDescription.trim().length > 300) {
      setError('La descripción puede tener hasta 300 caracteres')
      return
    }

    setLoading(true)
    setError(null)
    setView('recipe')

    try {
      // "Otra versión" repite el último pedido; si no, se arma uno nuevo con la descripción y los filtros
      const ingredients = remix ? lastRequest : [mealDescription.trim()].concat(selectedFilters)
      const response = await axios.post(
        `${API_URL}/recipes/recommend`,
        { ingredients, remix },
        { headers: authHeaders() }
      )
      setRecipe(response.data)
      setLastRequest(ingredients)
    } catch (err) {
      setError(errorText(err, 'Error al generar la receta. Por favor intenta de nuevo.'))
    } finally {
      setLoading(false)
    }
  }

  const saveRecipe = async () => {
    setSaving(true)
    setError(null)
    try {
      const { id, ...data } = recipe
      const response = await axios.post(`${API_URL}/recipes`, data, { headers: authHeaders() })
      setRecipe(response.data)
      setSaved([response.data, ...saved])
    } catch (err) {
      setError(errorText(err, 'No se pudo guardar la receta.'))
    } finally {
      setSaving(false)
    }
  }

  const deleteRecipe = async (target) => {
    if (!window.confirm(`¿Borrar "${target.name}" de tus recetas?`)) return
    try {
      await axios.delete(`${API_URL}/recipes/${target.id}`, { headers: authHeaders() })
      setSaved(saved.filter((r) => r.id !== target.id))
      if (recipe?.id === target.id) setRecipe(null)
    } catch (err) {
      setError(errorText(err, 'No se pudo borrar la receta.'))
    }
  }

  const openSaved = (r) => {
    setRecipe(r)
    setLastRequest(null)
    setView('recipe')
  }

  return (
    <div className="app">
      {/* Columna Izquierda - Fija */}
      <div className="left-column">
        <div className="left-column-content">
          {/* Header */}
          <header className="app-header">
            <div className="header-left">
              <h1 className="app-title">Generador de Recetas con IA</h1>
              <span className="ai-badge">IA</span>
            </div>
            {user && (
              <div className="user-menu">
                <button
                  onClick={() => setView(view === 'saved' ? 'recipe' : 'saved')}
                  className="btn-logout"
                  aria-pressed={view === 'saved'}
                >
                  Mis recetas ({saved.length})
                </button>
                <span className="user-name">{user.first_name} {user.last_name}</span>
                <button onClick={handleLogout} className="btn-logout">
                  Salir
                </button>
              </div>
            )}
          </header>

          {/* Sección de descripción */}
          <div className="description-section">
            <h2 className="section-title">Describe tu comida o ingredientes</h2>
            <textarea
              className="description-input"
              value={mealDescription}
              onChange={(e) => setMealDescription(e.target.value)}
              placeholder="ej., desayuno rápido con huevos, curry vegetariano, pasta con ingredientes que tengo..."
              rows={6}
            />
          </div>

          {/* Filtros */}
          <div className="filters-container">
            {availableFilters.map((filter) => (
              <button
                key={filter}
                className={`filter-tag ${selectedFilters.includes(filter) ? 'active' : ''}`}
                onClick={() => toggleFilter(filter)}
              >
                <svg className="plus-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <line x1="12" y1="5" x2="12" y2="19"/>
                  <line x1="5" y1="12" x2="19" y2="12"/>
                </svg>
                {filter}
              </button>
            ))}
          </div>

          {/* Tip */}
          <p className="tip-text">
            Tip: Incluye ingredientes principales, métodos de cocción o tipo de cocina para mejores resultados
          </p>

          {/* Error message */}
          {error && (
            <div className="error-message">
              {error}
            </div>
          )}

          {/* Botón principal */}
          <div className="btn-wrapper">
            <button
              className="btn-primary"
              onClick={() => getRecipe(false)}
              disabled={loading || !mealDescription.trim()}
            >
              {loading ? 'Generando receta...' : 'Encuéntrame recetas'}
            </button>
          </div>

          {/* Footer */}
          <footer className="app-footer">
            <svg className="filter-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>
            </svg>
            <span>Preferencias dietéticas</span>
          </footer>
        </div>
      </div>

      {/* Columna Derecha - Scrollable */}
      <div className="right-column">
        {view === 'saved' ? (
          <div className="saved-list">
            <h2 className="recipe-title">Mis recetas</h2>
            {saved.length === 0 ? (
              <p className="recipe-description">Todavía no guardaste ninguna. Cuando una receta te guste, tocá "Guardar".</p>
            ) : (
              saved.map((r) => (
                <div key={r.id} className="saved-item">
                  <button className="saved-open" onClick={() => openSaved(r)}>
                    <span className="saved-name">{r.name}</span>
                    <span className="saved-meta">
                      {[r.cooking_time, r.difficulty, r.servings].filter(Boolean).join(' · ')}
                    </span>
                  </button>
                  <button className="btn-secondary" onClick={() => deleteRecipe(r)} aria-label={`Borrar ${r.name}`}>
                    Borrar
                  </button>
                </div>
              ))
            )}
          </div>
        ) : recipe ? (
          <div className="recipe-card">
            <h2 className="recipe-title">{recipe.name}</h2>
            <p className="recipe-description">{recipe.description}</p>
            
            <div className="recipe-meta">
              {recipe.prep_time && (
                <span className="meta-tag">Prep: {recipe.prep_time}</span>
              )}
              {recipe.cooking_time && (
                <span className="meta-tag">Cocción: {recipe.cooking_time}</span>
              )}
              {recipe.servings && (
                <span className="meta-tag">Porciones: {recipe.servings}</span>
              )}
              {recipe.difficulty && (
                <span className="meta-tag">{recipe.difficulty}</span>
              )}
              {recipe.calories && (
                <span className="meta-tag">
                  {recipe.calories.toLowerCase().includes('cal') ? recipe.calories : `${recipe.calories} cal`}
                </span>
              )}
            </div>

            <div className="recipe-section">
              <h3>Ingredientes:</h3>
              <ul>
                {recipe.ingredients.map((ingredient, index) => (
                  <li key={index}>{ingredient}</li>
                ))}
              </ul>
            </div>

            <div className="recipe-section">
              <h3>Instrucciones:</h3>
              <ol>
                {recipe.instructions.map((instruction, index) => (
                  <li key={index}>{instruction}</li>
                ))}
              </ol>
            </div>

            {recipe.created_by_ai && (
              <div className="ai-badge-recipe">
                ✨ Generado con Inteligencia Artificial
              </div>
            )}

            <div className="recipe-actions">
              {recipe.id ? (
                <>
                  <span className="saved-badge">Guardada en Mis recetas</span>
                  <button className="btn-secondary" onClick={() => deleteRecipe(recipe)}>Borrar</button>
                </>
              ) : (
                <button className="btn-primary" onClick={saveRecipe} disabled={saving}>
                  {saving ? 'Guardando...' : 'Guardar'}
                </button>
              )}
              {lastRequest && (
                <button className="btn-secondary" onClick={() => getRecipe(true)} disabled={loading}>
                  {loading ? 'Pensando otra...' : 'Otra versión'}
                </button>
              )}
            </div>
          </div>
        ) : (
          <div className="empty-state">
            <p>Ingresa tus ingredientes y haz clic en "Encuéntrame recetas" para generar una receta personalizada.</p>
          </div>
        )}
      </div>
    </div>
  )
}

export default App
