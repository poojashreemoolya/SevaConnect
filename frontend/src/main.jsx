
import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { LanguageProvider } from './context/LanguageContext.jsx'

import './index.css'
import App from './App.jsx'
import GovernmentServices from './components/GovernmentServices.jsx'
import ServiceDetails from './pages/ServiceDetails.jsx'
import Offices from './pages/Offices.jsx'
import Announcements from './pages/Announcements.jsx'
import Schemes from './pages/Schemes.jsx'
import SchemeDetails from './pages/SchemeDetails.jsx'
import StagingSchemes from './pages/StagingSchemes.jsx'
import StagingSchemeDetails from './pages/StagingSchemeDetails.jsx'

createRoot(document.getElementById('root')).render(
  <StrictMode>
  <LanguageProvider>
    <BrowserRouter>
      <Routes>
        {/* Homepage */}
        <Route path="/" element={<App />} />

        {/* Government Services */}
        <Route path="/services" element={<GovernmentServices />} />
        <Route path="/services/:id" element={<ServiceDetails />} />

        {/* Existing SevaConnect Schemes */}
        <Route path="/schemes" element={<Schemes />} />
        <Route path="/schemes/:id" element={<SchemeDetails />} />

        {/* Imported Scheme Records */}
        <Route path="/staging-schemes" element={<StagingSchemes />} />
        <Route
          path="/staging-schemes/:id"
          element={<StagingSchemeDetails />}
        />

        {/* Local Information */}
        <Route path="/offices" element={<Offices />} />
        <Route path="/announcements" element={<Announcements />} />
            </Routes>
    </BrowserRouter>
  </LanguageProvider>
</StrictMode>,
)
