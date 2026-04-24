import { useEffect, useState } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import api from '../../services/api'
import { format } from 'date-fns'
import {
  BookOpenIcon,
  CurrencyDollarIcon,
  BuildingLibraryIcon,
  DocumentTextIcon,
  CalendarIcon,
  ArrowRightIcon,
} from '@heroicons/react/24/outline'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const { user, isStudent } = useAuth()
  const [dashboardData, setDashboardData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      if (isStudent()) {
        const response = await api.get('/students/dashboard/')
        setDashboardData(response.data)
      }
    } catch (error) {
      console.error('Failed to fetch dashboard:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-600">Here's what's happening with your academic journey</p>
        </div>
        <div className="text-sm text-gray-500">
          {format(new Date(), 'EEEE, MMMM do, yyyy')}
        </div>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <QuickStatCard
          title="My Courses"
          value={dashboardData?.current_enrollments?.length || 0}
          icon={BookOpenIcon}
          color="blue"
          link="/my-courses"
        />
        <QuickStatCard
          title="Pending Fees"
          value={dashboardData?.pending_fees?.length || 0}
          icon={CurrencyDollarIcon}
          color="red"
          link="/fees"
        />
        <QuickStatCard
          title="Library Books"
          value="3"
          icon={BuildingLibraryIcon}
          color="green"
          link="/library/my-borrows"
        />
        <QuickStatCard
          title="Transcripts"
          value="1"
          icon={DocumentTextIcon}
          color="purple"
          link="/transcript"
        />
      </div>

      {/* Main Content Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Current Courses */}
        <div className="lg:col-span-2 card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-gray-900">Current Courses</h2>
            <Link to="/my-courses" className="text-blue-600 hover:text-blue-700 text-sm flex items-center">
              View All <ArrowRightIcon className="w-4 h-4 ml-1" />
            </Link>
          </div>
          
          {dashboardData?.current_enrollments?.length > 0 ? (
            <div className="space-y-3">
              {dashboardData.current_enrollments.slice(0, 4).map((enrollment) => (
                <div key={enrollment.id} className="flex items-center p-3 bg-gray-50 rounded-lg">
                  <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center mr-4">
                    <BookOpenIcon className="w-5 h-5 text-blue-600" />
                  </div>
                  <div className="flex-1">
                    <h3 className="font-medium text-gray-900">
                      {enrollment.course_details?.name || enrollment.course}
                    </h3>
                    <p className="text-sm text-gray-500">
                      {enrollment.course_details?.code || ''} • {enrollment.semester} {enrollment.year}
                    </p>
                  </div>
                  {enrollment.grade ? (
                    <span className="badge badge-green">{enrollment.grade}</span>
                  ) : (
                    <span className="badge badge-yellow">In Progress</span>
                  )}
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-8 text-gray-500">
              <BookOpenIcon className="w-12 h-12 mx-auto mb-3 text-gray-300" />
              <p>No courses enrolled yet</p>
              <Link to="/my-courses" className="text-blue-600 hover:text-blue-700 mt-2 inline-block">
                Enroll in courses
              </Link>
            </div>
          )}
        </div>

        {/* Side Panel */}
        <div className="space-y-6">
          {/* Upcoming Events */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Upcoming</h2>
            <div className="space-y-3">
              <UpcomingItem
                title="Midterm Examination"
                date="2024-07-15"
                type="exam"
              />
              <UpcomingItem
                title="Assignment Deadline"
                date="2024-07-10"
                type="assignment"
              />
              <UpcomingItem
                title="Library Book Due"
                date="2024-07-08"
                type="library"
              />
            </div>
          </div>

          {/* Quick Links */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Links</h2>
            <div className="space-y-2">
              <QuickLink to="/timetable" icon={CalendarIcon} text="View Timetable" />
              <QuickLink to="/fees" icon={CurrencyDollarIcon} text="Pay Fees" />
              <QuickLink to="/library" icon={BuildingLibraryIcon} text="Library Catalog" />
              <QuickLink to="/transcript" icon={DocumentTextIcon} text="Download Transcript" />
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function QuickStatCard({ title, value, icon: Icon, color, link }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    red: 'bg-red-50 text-red-600',
    green: 'bg-green-50 text-green-600',
    purple: 'bg-purple-50 text-purple-600',
  }

  return (
    <Link to={link} className="card hover:shadow-md transition-shadow">
      <div className="flex items-center">
        <div className={`w-12 h-12 rounded-lg flex items-center justify-center mr-4 ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </Link>
  )
}

function UpcomingItem({ title, date, type }) {
  const typeColors = {
    exam: 'bg-red-100 text-red-600',
    assignment: 'bg-blue-100 text-blue-600',
    library: 'bg-green-100 text-green-600',
  }

  return (
    <div className="flex items-center p-3 bg-gray-50 rounded-lg">
      <div className={`w-2 h-12 rounded-full mr-3 ${typeColors[type]}`}></div>
      <div className="flex-1">
        <h3 className="font-medium text-gray-900">{title}</h3>
        <p className="text-sm text-gray-500">{format(new Date(date), 'MMM do, yyyy')}</p>
      </div>
    </div>
  )
}

function QuickLink({ to, icon: Icon, text }) {
  return (
    <Link
      to={to}
      className="flex items-center p-3 rounded-lg hover:bg-gray-50 transition-colors"
    >
      <Icon className="w-5 h-5 text-gray-400 mr-3" />
      <span className="text-gray-700">{text}</span>
    </Link>
  )
}
