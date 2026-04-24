import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { AuthProvider } from './contexts/AuthContext'
import { ProtectedRoute } from './components/ProtectedRoute'

// Layouts
import MainLayout from './layouts/MainLayout'
import AuthLayout from './layouts/AuthLayout'

// Auth Pages
import Login from './pages/auth/Login'
import Register from './pages/auth/Register'

// Dashboard Pages
import Dashboard from './pages/dashboard/Dashboard'

// Student Pages
import StudentProfile from './pages/students/Profile'
import MyCourses from './pages/students/MyCourses'
import MyTranscript from './pages/students/MyTranscript'
import MyTimetable from './pages/students/MyTimetable'

// Admissions Pages
import Apply from './pages/admissions/Apply'
import ApplicationStatus from './pages/admissions/ApplicationStatus'

// Finance Pages
import MyFees from './pages/finance/MyFees'

// Library Pages
import LibraryCatalog from './pages/library/Catalog'
import MyBorrows from './pages/library/MyBorrows'

// Admin Pages
import AdminDashboard from './pages/admin/AdminDashboard'
import UserManagement from './pages/admin/UserManagement'
import CourseManagement from './pages/admin/CourseManagement'
import FeeStructure from './pages/admin/FeeStructure'

// Not Found
import NotFound from './pages/NotFound'

function App() {
  return (
    <AuthProvider>
      <Router>
        <Routes>
          {/* Auth Routes */}
          <Route element={<AuthLayout />}>
            <Route path="/login" element={<Login />} />
            <Route path="/register" element={<Register />} />
          </Route>

          {/* Protected Routes */}
          <Route element={<ProtectedRoute><MainLayout /></ProtectedRoute>}>
            {/* Dashboard */}
            <Route path="/" element={<Dashboard />} />
            
            {/* Student Routes */}
            <Route path="/profile" element={<StudentProfile />} />
            <Route path="/my-courses" element={<MyCourses />} />
            <Route path="/transcript" element={<MyTranscript />} />
            <Route path="/timetable" element={<MyTimetable />} />
            
            {/* Admissions Routes */}
            <Route path="/admissions/apply" element={<Apply />} />
            <Route path="/admissions/status" element={<ApplicationStatus />} />
            
            {/* Finance Routes */}
            <Route path="/fees" element={<MyFees />} />
            
            {/* Library Routes */}
            <Route path="/library" element={<LibraryCatalog />} />
            <Route path="/library/my-borrows" element={<MyBorrows />} />
            
            {/* Admin Routes */}
            <Route path="/admin" element={<AdminDashboard />} />
            <Route path="/admin/users" element={<UserManagement />} />
            <Route path="/admin/courses" element={<CourseManagement />} />
            <Route path="/admin/fees" element={<FeeStructure />} />
          </Route>

          {/* Not Found */}
          <Route path="/not-found" element={<NotFound />} />
          <Route path="*" element={<Navigate to="/not-found" replace />} />
        </Routes>
      </Router>
    </AuthProvider>
  )
}

export default App
