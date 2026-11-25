import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'

import './index.css'
import App from './App.jsx'
import GovernmentServices from './components/GovernmentServices.jsx'
import ServiceDetails from './pages/ServiceDetails.jsx'
import Offices from './pages/Offices.jsx'
import Announcements from './pages/Announcements.jsx'
import Schemes from './pages/Schemes.jsx'
import SchemeDetails from './pages/SchemeDetails.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<App />} />

        <Route path="/services" element={<GovernmentServices />} />
        <Route path="/services/:id" element={<ServiceDetails />} />
        <Route path="/schemes" element={<Schemes />} />
        <Route path="/schemes/:id" element={<SchemeDetails />} />

        <Route path="/offices" element={<Offices />} />
        <Route path="/announcements" element={<Announcements />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)

