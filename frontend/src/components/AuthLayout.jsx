import { Brand, Icon } from './ui'
import '../styles/Login.css'

const POINTS = [
  ['pot', 'Recetas con lo que ya tenés en la heladera'],
  ['sparkle', 'Pedile otra versión si la primera no te convence'],
  ['bookmark', 'Guardá tus favoritas para volver a cocinarlas'],
]

// Marco de las pantallas de ingreso: la marca a la izquierda y el formulario a la derecha.
export default function AuthLayout({ title, subtitle, children, footer }) {
  return (
    <div className="auth">
      <aside className="auth-aside">
        <Brand />
        <div className="auth-pitch">
          <h2>Decinos qué tenés. Nosotros te decimos qué cocinar.</h2>
          <ul>
            {POINTS.map(([icon, text]) => (
              <li key={text}>
                <span className="auth-point-icon">
                  <Icon name={icon} size={16} />
                </span>
                {text}
              </li>
            ))}
          </ul>
        </div>
        <p className="auth-small">Proyecto de Emma Seo · React, FastAPI y OpenAI</p>
      </aside>

      <main className="auth-main">
        <div className="auth-card">
          <div className="auth-mobile-brand">
            <Brand />
          </div>
          <h1>{title}</h1>
          <p className="muted">{subtitle}</p>
          {children}
          <p className="auth-switch">{footer}</p>
        </div>
      </main>
    </div>
  )
}
