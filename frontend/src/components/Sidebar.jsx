import { NavLink, useLocation } from 'react-router-dom'
import { useAuth } from '../contexts/AuthContext'
import {
  HomeIcon,
  UserIcon,
  BookOpenIcon,
  DocumentTextIcon,
  CalendarIcon,
  AcademicCapIcon,
  CurrencyDollarIcon,
  BuildingLibraryIcon,
  UsersIcon,
  Cog6ToothIcon,
  ArrowLeftOnRectangleIcon,
} from '@heroicons/react/24/outline'

const navigation = [
  { name: 'Dashboard', href: '/', icon: HomeIcon, roles: ['student', 'faculty', 'admin', 'finance', 'library'] },
  { name: 'My Profile', href: '/profile', icon: UserIcon, roles: ['student', 'faculty'] },
  { name: 'My Courses', href: '/my-courses', icon: BookOpenIcon, roles: ['student'] },
  { name: 'Transcript', href: '/transcript', icon: DocumentTextIcon, roles: ['student'] },
  { name: 'Timetable', href: '/timetable', icon: CalendarIcon, roles: ['student'] },
  { name: 'Apply for Admission', href: '/admissions/apply', icon: AcademicCapIcon, roles: ['student'] },
  { name: 'Application Status', href: '/admissions/status', icon: DocumentTextIcon, roles: ['student'] },
  { name: 'My Fees', href: '/fees', icon: CurrencyDollarIcon, roles: ['student'] },
  { name: 'Library', href: '/library', icon: BuildingLibraryIcon, roles: ['student', 'faculty', 'library'] },
  { name: 'My Borrows', href: '/library/my-borrows', icon: BookOpenIcon, roles: ['student', 'faculty'] },
  { name: 'Admin Panel', href: '/admin', icon: Cog6ToothIcon, roles: ['admin'] },
  { name: 'User Management', href: '/admin/users', icon: UsersIcon, roles: ['admin'] },
  { name: 'Courses', href: '/admin/courses', icon: AcademicCapIcon, roles: ['admin'] },
  { name: 'Fee Structure', href: '/admin/fees', icon: CurrencyDollarIcon, roles: ['admin', 'finance'] },
]

export default function Sidebar() {
  const { logout, user, isStudent, isFaculty, isAdmin, isFinance, isLibrary } = useAuth()
  const location = useLocation()

  const getRole = () => {
    if (isStudent()) return 'student'
    if (isFaculty()) return 'faculty'
    if (isAdmin()) return 'admin'
    if (isFinance()) return 'finance'
    if (isLibrary()) return 'library'
    return 'student'
  }

  const userRole = getRole()

  const filteredNavigation = navigation.filter(item => 
    item.roles.includes(userRole)
  )

  return (
    <aside className="w-64 bg-white border-r border-gray-200 flex flex-col h-screen">
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-blue-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-lg">B</span>
          </div>
          <div>
            <h1 className="font-bold text-gray-900">BMI University</h1>
            <p className="text-xs text-gray-500">UMS v1.0</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto py-4">
        <ul className="space-y-1 px-3">
          {filteredNavigation.map((item) => {
            const Icon = item.icon
            const isActive = location.pathname === item.href
            
            return (
              <li key={item.name}>
                <NavLink
                  to={item.href}
                  className={`sidebar-link ${isActive ? 'active' : ''}`}
                >
                  <Icon className="w-5 h-5 mr-3" />
                  {item.name}
                </NavLink>
              </li>
            )
          })}
        </ul>
      </nav>

      <div className="p-4 border-t border-gray-200">
        <div className="mb-4 px-4">
          <p className="text-sm font-medium text-gray-900">{user?.full_name}</p>
          <p className="text-xs text-gray-500 capitalize">{user?.role}</p>
        </div>
        <button
          onClick={logout}
          className="w-full flex items-center px-4 py-3 text-red-600 hover:bg-red-50 rounded-lg transition-colors font-medium"
        >
          <ArrowLeftOnRectangleIcon className="w-5 h-5 mr-3" />
          Logout
        </button>
      </div>
    </aside>
  )
}
