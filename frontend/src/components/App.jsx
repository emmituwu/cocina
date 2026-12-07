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
  const navigate = useNavigate()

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
    }).catch(() => {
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

  const getRecipe = async () => {
    if (!mealDescription.trim()) {
      setError('Por favor describe tu comida o ingredientes')
      return
    }

    if (mealDescription.trim().length > 300) {
      setError('La descripción puede tener hasta 300 caracteres')
      return
    }

    setLoading(true)
    setError(null)
    setRecipe(null)

    try {
      const token = localStorage.getItem('token')
      
      // Enviar la descripción completa junto con los filtros
      // La IA procesará mejor el contexto completo
      const ingredients = [mealDescription.trim()].concat(selectedFilters)
      
      const response = await axios.post(
        `${API_URL}/recipes/recommend`,
        { ingredients: ingredients },
        {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        }
      )
      setRecipe(response.data)
    } catch (err) {
      // detail puede venir como lista (errores de validación): solo se muestra si es texto
      const detail = err.response?.data?.detail
      setError(typeof detail === 'string' ? detail : 'Error al generar la receta. Por favor intenta de nuevo.')
      console.error('Error:', err)
    } finally {
      setLoading(false)
    }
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
              onClick={getRecipe}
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
        {recipe ? (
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
