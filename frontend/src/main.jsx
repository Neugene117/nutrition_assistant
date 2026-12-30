import '@fontsource-variable/bricolage-grotesque'
import '@fontsource-variable/figtree'
import './index.css'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'
import App from './App'
import Simple from './Simple'
import { AppProvider } from './store'

// The normal address shows one screen: questions and the 3D body.
// /lecturer opens the full version with every page, for the project demonstration.
const full = /^\/lecturer(\/|$)/.test(location.pathname) || (import.meta.env.DEV && location.pathname.startsWith('/render'))
const base = location.pathname.startsWith('/lecturer') ? '/lecturer' : '/'

createRoot(document.getElementById('root')).render(<BrowserRouter basename={base}><AppProvider>{full ? <App /> : <Simple />}</AppProvider></BrowserRouter>)
