import React from 'react'
import ReactDOM from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { SimulationProvider } from './hooks/useSimulationState'
import CandidateSelectPage from './pages/CandidateSelectPage'
import ArrondissementSelectPage from './pages/ArrondissementSelectPage'
import LifestyleSelectPage from './pages/LifestyleSelectPage'
import LoadingPage from './pages/LoadingPage'
import ResultCardPage from './pages/ResultCardPage'
import GraphPage from './pages/GraphPage'
import SharedResultPage from './pages/SharedResultPage'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <BrowserRouter>
      <SimulationProvider>
        <Routes>
          <Route path="/" element={<CandidateSelectPage />} />
          <Route path="/arrondissement" element={<ArrondissementSelectPage />} />
          <Route path="/mode-de-vie" element={<LifestyleSelectPage />} />
          <Route path="/chargement" element={<LoadingPage />} />
          <Route path="/resultat" element={<ResultCardPage />} />
          <Route path="/graphe" element={<GraphPage />} />
          <Route path="/result/:slug" element={<SharedResultPage />} />
        </Routes>
      </SimulationProvider>
    </BrowserRouter>
  </React.StrictMode>,
)
