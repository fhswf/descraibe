import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import { JobProvider } from './hooks/useJob'
import { ClientErrorBoundary } from './components/ClientErrorBoundary'
import { installClientErrorReporting } from './utils/clientErrorReporting'
import './index.css'

installClientErrorReporting()

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <ClientErrorBoundary>
      <JobProvider>
        <App />
      </JobProvider>
    </ClientErrorBoundary>
  </React.StrictMode>,
)
