import React, { useEffect, useState } from 'react'
import axios from 'axios'
import { useNavigate } from 'react-router-dom'
import { API_URL } from '../config/api'
import { Brand, Icon, Spinner } from './ui'
import '../styles/App.css'

const FILTERS = [
  'Comida Rápida',
  'Vegetariano',
  'Freidora de Aire',
  'Una Olla',
  'Sin Gluten',
  'Bajo en Calorías',
  '30 Minutos',
  'Postre',
]

const EXAMPLES = [
  'Desayuno rápido con huevos',
  'Tengo arroz, pollo y un morrón',
  'Algo dulce sin horno',
]

const MAX_LENGTH = 300

const authHeaders = () => ({ Authorization: `Bearer ${localStorage.getItem('token')}` })

// detail puede venir como lista (errores de validación): solo se muestra si es texto
const errorText = (err, fallback) => {
  const detail = err.response?.data?.detail
  return typeof detail === 'string' ? detail : fallback
}

const initials = (user) =>
  [user?.first_name, user?.last_name].filter(Boolean).map((n) => n[0].toUpperCase()).join('') || '?'

const withCalories = (value) => (/cal/i.test(value) ? value : `${value} kcal`)

function Stats({ recipe, compact = false }) {
  const items = [
    ['clock', 'Preparación', recipe.prep_time],
    ['flame', 'Cocción', recipe.cooking_time],
    ['users', 'Porciones', recipe.servings],
    ['gauge', 'Dificultad', recipe.difficulty],
    ['bolt', 'Calorías', recipe.calories && withCalories(recipe.calories)],
  ].filter(([, , value]) => value)

  if (compact) {
    const pick = ['Cocción', 'Dificultad', 'Calorías']
    return <p className="saved-stats">{items.filter(([, label]) => pick.includes(label)).map(([, , v]) => v).join(' · ')}</p>
  }

  return (
    <dl className="stats">
      {items.map(([icon, label, value]) => (
        <div key={label} className="stat">
          <Icon name={icon} size={18} className="stat-icon" />
          <div>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        </div>
      ))}
    </dl>
  )
}

function RecipeView({ recipe, onSave, saving, onRemix, canRemix, loading, onDelete }) {
  // Los ingredientes se pueden ir tildando mientras se cocina
  const [checked, setChecked] = useState(() => new Set())
  const toggle = (i) => {
    const next = new Set(checked)
    next.has(i) ? next.delete(i) : next.add(i)
    setChecked(next)
  }

  return (
    <article className="recipe card">
      <header className="recipe-head">
        <span className={`tag ${recipe.created_by_ai ? 'tag-ai' : ''}`}>
          <Icon name={recipe.created_by_ai ? 'sparkle' : 'pot'} size={14} />
          {recipe.created_by_ai ? 'Creada con IA' : 'Receta de la casa'}
        </span>
        <h2 className="recipe-name">{recipe.name}</h2>
        {recipe.description && <p className="recipe-desc">{recipe.description}</p>}
      </header>

      <Stats recipe={recipe} />

      <div className="recipe-body">
        <section className="ingredients" aria-labelledby="ingredientes">
          <h3 id="ingredientes">
            Ingredientes <span className="count-muted">{recipe.ingredients.length}</span>
          </h3>
          <ul>
            {recipe.ingredients.map((item, i) => (
              <li key={i}>
                <label className={checked.has(i) ? 'is-done' : ''}>
                  <input type="checkbox" checked={checked.has(i)} onChange={() => toggle(i)} />
                  <span className="checkmark" aria-hidden="true">
                    <Icon name="check" size={12} />
                  </span>
                  <span>{item}</span>
                </label>
              </li>
            ))}
          </ul>
        </section>

        <section className="steps" aria-labelledby="pasos">
          <h3 id="pasos">Paso a paso</h3>
          <ol>
            {recipe.instructions.map((step, i) => (
              <li key={i}>
                <span className="step-num" aria-hidden="true">{i + 1}</span>
                <p>{step}</p>
              </li>
            ))}
          </ol>
        </section>
      </div>

      <footer className="recipe-actions">
        {recipe.id ? (
          <>
            <span className="saved-note">
              <Icon name="check" size={16} /> Guardada en Mis recetas
            </span>
            <button className="btn btn-ghost" onClick={() => onDelete(recipe)}>
              <Icon name="trash" size={16} /> Borrar
            </button>
          </>
        ) : (
          <button className="btn btn-primary" onClick={onSave} disabled={saving}>
            {saving ? <Spinner /> : <Icon name="bookmark" size={16} />}
            {saving ? 'Guardando…' : 'Guardar receta'}
          </button>
        )}
        {canRemix && (
          <button className="btn btn-secondary" onClick={onRemix} disabled={loading}>
            <Icon name="refresh" size={16} /> Otra versión
          </button>
        )}
        <button className="btn btn-ghost push-right" onClick={() => window.print()}>
          <Icon name="print" size={16} /> Imprimir
        </button>
      </footer>
    </article>
  )
}

function RecipeSkeleton() {
  return (
    <div className="recipe card skeleton" aria-busy="true" aria-label="Preparando la receta">
      <div className="sk sk-tag" />
      <div className="sk sk-title" />
      <div className="sk sk-line" />
      <div className="sk sk-line short" />
      <div className="sk sk-stats" />
      <div className="recipe-body">
        <div>{[1, 2, 3, 4, 5].map((i) => <div key={i} className="sk sk-line" />)}</div>
        <div>{[1, 2, 3, 4].map((i) => <div key={i} className="sk sk-block" />)}</div>
      </div>
    </div>
  )
}

function EmptyState({ onPick }) {
  return (
    <div className="empty card">
      <div className="empty-art" aria-hidden="true">
        <Icon name="pot" size={40} />
      </div>
      <h2>Tu próxima receta aparece acá</h2>
      <p>Escribí qué tenés en la heladera o qué se te antoja. Si no se te ocurre nada, probá con uno de estos:</p>
      <div className="examples">
        {EXAMPLES.map((text) => (
          <button key={text} className="example" onClick={() => onPick(text)}>
            {text} <Icon name="arrow" size={14} />
          </button>
        ))}
      </div>
    </div>
  )
}

function SavedList({ saved, onOpen, onDelete, onCook }) {
  const [confirming, setConfirming] = useState(null)

  if (saved.length === 0) {
    return (
      <div className="empty card">
        <div className="empty-art" aria-hidden="true">
          <Icon name="bookmark" size={36} />
        </div>
        <h2>Todavía no guardaste recetas</h2>
        <p>Cuando una receta te guste, tocá “Guardar receta” y la vas a encontrar acá.</p>
        <button className="btn btn-primary" onClick={onCook}>Buscar una receta</button>
      </div>
    )
  }

  return (
    <section className="saved" aria-labelledby="mis-recetas">
      <div className="saved-header">
        <h1 id="mis-recetas">Mis recetas</h1>
        <p className="muted">{saved.length === 1 ? '1 receta guardada' : `${saved.length} recetas guardadas`}</p>
      </div>
      <ul className="saved-grid">
        {saved.map((r) => (
          <li key={r.id} className="saved-card card">
            <button className="saved-open" onClick={() => onOpen(r)}>
              <span className={`tag ${r.created_by_ai ? 'tag-ai' : ''}`}>
                {r.created_by_ai ? 'Creada con IA' : 'Receta de la casa'}
              </span>
              <span className="saved-name">{r.name}</span>
              {r.description && <span className="saved-desc">{r.description}</span>}
              <Stats recipe={r} compact />
            </button>
            <div className="saved-foot">
              {confirming === r.id ? (
                <>
                  <span className="confirm-text">¿Borrarla?</span>
                  <button className="btn btn-danger btn-sm" onClick={() => onDelete(r)}>Sí, borrar</button>
                  <button className="btn btn-ghost btn-sm" onClick={() => setConfirming(null)}>Cancelar</button>
                </>
              ) : (
                <>
                  <button className="btn btn-ghost btn-sm" onClick={() => onOpen(r)}>Ver receta</button>
                  <button
                    className="icon-btn"
                    onClick={() => setConfirming(r.id)}
                    aria-label={`Borrar ${r.name}`}
                    title="Borrar"
                  >
                    <Icon name="trash" size={16} />
                  </button>
                </>
              )}
            </div>
          </li>
        ))}
      </ul>
    </section>
  )
}

function App() {
  const [mealDescription, setMealDescription] = useState('')
  const [selectedFilters, setSelectedFilters] = useState([])
  const [recipe, setRecipe] = useState(null)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [user, setUser] = useState(null)
  const [saved, setSaved] = useState([])
  const [view, setView] = useState('cook') // 'cook' o 'saved'
  const [lastRequest, setLastRequest] = useState(null)
  const [saving, setSaving] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const userData = localStorage.getItem('user')
    if (userData) setUser(JSON.parse(userData))

    const token = localStorage.getItem('token')
    if (!token) {
      navigate('/login')
      return
    }

    // Verifica que el token siga sirviendo y trae las recetas guardadas
    axios
      .get(`${API_URL}/auth/me`, { headers: authHeaders() })
      .then(() => axios.get(`${API_URL}/recipes`, { headers: authHeaders() }))
      .then((r) => setSaved(r.data))
      .catch(() => {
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
    setSelectedFilters((current) =>
      current.includes(filter) ? current.filter((f) => f !== filter) : [...current, filter]
    )
  }

  const getRecipe = async (remix = false, text = mealDescription) => {
    if (!remix && !text.trim()) {
      setError('Contanos qué querés comer o qué ingredientes tenés.')
      return
    }

    setLoading(true)
    setError(null)
    setView('cook')

    try {
      // "Otra versión" repite el último pedido; si no, se arma uno nuevo con la descripción y los filtros
      const ingredients = remix ? lastRequest : [text.trim()].concat(selectedFilters)
      const response = await axios.post(
        `${API_URL}/recipes/recommend`,
        { ingredients, remix },
        { headers: authHeaders() }
      )
      setRecipe(response.data)
      setLastRequest(ingredients)
    } catch (err) {
      setError(errorText(err, 'No pudimos generar la receta. Probá de nuevo.'))
    } finally {
      setLoading(false)
    }
  }

  const pickExample = (text) => {
    setMealDescription(text)
    getRecipe(false, text)
  }

  const saveRecipe = async () => {
    setSaving(true)
    setError(null)
    try {
      const { id, ...data } = recipe
      const response = await axios.post(`${API_URL}/recipes`, data, { headers: authHeaders() })
      setRecipe(response.data)
      setSaved((current) => [response.data, ...current])
    } catch (err) {
      setError(errorText(err, 'No se pudo guardar la receta.'))
    } finally {
      setSaving(false)
    }
  }

  const deleteRecipe = async (target) => {
    try {
      await axios.delete(`${API_URL}/recipes/${target.id}`, { headers: authHeaders() })
      setSaved((current) => current.filter((r) => r.id !== target.id))
      if (recipe?.id === target.id) setRecipe(null)
    } catch (err) {
      setError(errorText(err, 'No se pudo borrar la receta.'))
    }
  }

  const openSaved = (r) => {
    setRecipe(r)
    setLastRequest(null)
    setError(null)
    setView('cook')
  }

  const length = mealDescription.length

  return (
    <div className="shell">
      <header className="topbar">
        <div className="topbar-inner">
          <Brand />

          <nav className="tabs" aria-label="Secciones">
            <button className="tab" aria-current={view === 'cook' ? 'page' : undefined} onClick={() => setView('cook')}>
              Cocinar
            </button>
            <button className="tab" aria-current={view === 'saved' ? 'page' : undefined} onClick={() => setView('saved')}>
              Mis recetas <span className="tab-count">{saved.length}</span>
            </button>
          </nav>

          <div className="account">
            <span className="avatar" aria-hidden="true">{initials(user)}</span>
            <span className="account-name">{user?.first_name}</span>
            <button className="icon-btn" onClick={handleLogout} aria-label="Cerrar sesión" title="Cerrar sesión">
              <Icon name="logout" size={18} />
            </button>
          </div>
        </div>
      </header>

      <main className="workspace">
        {view === 'saved' ? (
          <SavedList saved={saved} onOpen={openSaved} onDelete={deleteRecipe} onCook={() => setView('cook')} />
        ) : (
          <div className="cook">
            <section className="composer card" aria-labelledby="pedido">
              <h1 id="pedido">¿Qué tenés ganas de comer?</h1>
              <p className="muted">Contá ingredientes, antojos o cuánto tiempo tenés.</p>

              <form
                onSubmit={(e) => {
                  e.preventDefault()
                  getRecipe(false)
                }}
              >
                <label htmlFor="descripcion" className="sr-only">Tu pedido</label>
                <div className="field">
                  <textarea
                    id="descripcion"
                    value={mealDescription}
                    onChange={(e) => setMealDescription(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) getRecipe(false)
                    }}
                    placeholder="Ej.: tengo fideos, tomate y queso, algo rápido para dos"
                    maxLength={MAX_LENGTH}
                    rows={5}
                  />
                  <div className="field-foot">
                    <span>Ctrl + Enter para generar</span>
                    <span className={length > MAX_LENGTH * 0.9 ? 'near-limit' : ''}>
                      {length}/{MAX_LENGTH}
                    </span>
                  </div>
                </div>

                <fieldset className="filters">
                  <legend>Preferencias</legend>
                  <div className="chips">
                    {FILTERS.map((filter) => {
                      const on = selectedFilters.includes(filter)
                      return (
                        <button
                          key={filter}
                          type="button"
                          className="chip"
                          aria-pressed={on}
                          onClick={() => toggleFilter(filter)}
                        >
                          {on && <Icon name="check" size={14} />}
                          {filter}
                        </button>
                      )
                    })}
                  </div>
                </fieldset>

                {error && (
                  <div className="alert" role="alert">
                    {error}
                  </div>
                )}

                <button type="submit" className="btn btn-primary btn-block" disabled={loading || !mealDescription.trim()}>
                  {loading ? <Spinner /> : <Icon name="sparkle" size={18} />}
                  {loading ? 'Preparando tu receta…' : 'Generar receta'}
                </button>
              </form>
            </section>

            <section className="result" aria-live="polite">
              {loading ? (
                <RecipeSkeleton />
              ) : recipe ? (
                <RecipeView
                  key={recipe.name}
                  recipe={recipe}
                  onSave={saveRecipe}
                  saving={saving}
                  onRemix={() => getRecipe(true)}
                  canRemix={Boolean(lastRequest)}
                  loading={loading}
                  onDelete={deleteRecipe}
                />
              ) : (
                <EmptyState onPick={pickExample} />
              )}
            </section>
          </div>
        )}
      </main>
    </div>
  )
}

export default App
