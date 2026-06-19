import { BrowserRouter, Routes, Route } from 'react-router-dom'
import Navbar from './components/Navbar'
import Landing from './pages/Landing'
import CareerAdvisor from './pages/CareerAdvisor'
import HRRecruiter from './pages/HRRecruiter'

export default function App() {
  return (
    <BrowserRouter>
      <div className="min-h-screen">
        <Navbar />
        <Routes>
          <Route path="/" element={<Landing />} />
          <Route path="/career" element={<CareerAdvisor />} />
          <Route path="/hr" element={<HRRecruiter />} />
        </Routes>
      </div>
    </BrowserRouter>
  )
}
