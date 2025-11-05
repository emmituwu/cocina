import React, { useState, useEffect } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'
import { API_URL } from '../config/api'
import '../styles/App.css'

function App() {
  const [ingredients, setIngredients] = useState([])
  const [currentIngredient, setCurrentIngredient] = useState('')
  const [recipe, setRecipe] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [user, setUser] = useState(null)
  const navigate = useNavigate()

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

  const addIngredient = () => {
    if (currentIngredient.trim() && !ingredients.includes(currentIngredient.trim())) {
      setIngredients([...ingredients, currentIngredient.trim()])
      setCurrentIngredient('')
      setError(null)
    }
  }

  const removeIngredient = (ingredient) => {
    setIngredients(ingredients.filter(ing => ing !== ingredient))
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter') {
      addIngredient()
    }
  }

  const getRecipe = async () => {
    if (ingredients.length === 0) {
      setError('Por favor ingresa al menos un ingrediente')
      return
    }

    setLoading(true)
    setError(null)
    setRecipe(null)

    try {
      const token = localStorage.getItem('token')
      const response = await axios.post(
        `${API_URL}/recipes/recommend`,
        { ingredients: ingredients },
        {
          headers: token ? { Authorization: `Bearer ${token}` } : {}
        }
      )
      setRecipe(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || 'Error al generar la receta. Por favor intenta de nuevo.')
      console.error('Error:', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <div className="container">
        <header className="header">
          <div className="header-top">
            <div>
              <h1>Recomendador de Recetas con IA</h1>
              <p>Ingresa los ingredientes que tienes y te sugeriremos recetas deliciosas</p>
            </div>
            {user && (
              <div className="user-info">
                <span>{user.first_name} {user.last_name}</span>
                <button onClick={handleLogout} className="btn-logout">
                  Cerrar Sesión
                </button>
              </div>
            )}
          </div>
        </header>

        <div className="input-section">
          <div className="ingredient-input">
            <input
              type="text"
              value={currentIngredient}
              onChange={(e) => setCurrentIngredient(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Escribe un ingrediente y presiona Enter..."
              className="input"
            />
            <button onClick={addIngredient} className="btn-add">
              Agregar
            </button>
          </div>

          {ingredients.length > 0 && (
            <div className="ingredients-list">
              <h3>Ingredientes agregados:</h3>
              <div className="ingredients-tags">
                {ingredients.map((ingredient, index) => (
                  <span key={index} className="ingredient-tag">
                    {ingredient}
                    <button
                      onClick={() => removeIngredient(ingredient)}
                      className="remove-btn"
                    >
                      ×
                    </button>
                  </span>
                ))}
              </div>
              <button
                onClick={getRecipe}
                disabled={loading}
                className="btn-generate"
              >
                {loading ? 'Generando receta...' : 'Generar Receta'}
              </button>
            </div>
          )}
        </div>

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {recipe && (
          <div className="recipe-card">
            <h2>{recipe.name}</h2>
            <p className="recipe-description">{recipe.description}</p>
            
            <div className="recipe-meta">
              {recipe.prep_time && (
                <span className="meta-tag">Prep: {recipe.prep_time}</span>
              )}
              {recipe.cooking_time && (
                <span className="meta-tag">Cocción: {recipe.cooking_time}</span>
              )}
              {recipe.servings && (
                <span className="meta-tag">{recipe.servings}</span>
              )}
              {recipe.difficulty && (
                <span className="meta-tag">{recipe.difficulty}</span>
              )}
              {recipe.calories && (
                <span className="meta-tag">{recipe.calories}</span>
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
              <div className="ai-badge">
                Generado con Inteligencia Artificial
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default App

