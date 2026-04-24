import { useEffect, useState } from 'react'
import api from '../../services/api'
import { UsersIcon, BookOpenIcon, CurrencyDollarIcon, BuildingLibraryIcon, AcademicCapIcon } from '@heroicons/react/24/outline'

export default function AdminDashboard() {
  const [stats, setStats] = useState({
    students: 0,
    faculty: 0,
    courses: 0,
    applications: 0,
    pendingFees: 0,
    libraryBooks: 0,
  })
  const [recentApplications, setRecentApplications] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchDashboardData()
  }, [])

  const fetchDashboardData = async () => {
    try {
      // Fetch stats from various endpoints
      const [studentsRes, facultyRes, coursesRes, applicationsRes, feesRes, booksRes] = await Promise.allSettled([
        api.get('/auth/students/'),
        api.get('/auth/faculty/'),
        api.get('/courses/courses/'),
        api.get('/admissions/applications/'),
        api.get('/finance/student-fees/?status=pending'),
        api.get('/library/books/'),
      ])

      setStats({
        students: studentsRes.value?.data?.count || studentsRes.value?.data?.length || 0,
        faculty: facultyRes.value?.data?.count || facultyRes.value?.data?.length || 0,
        courses: coursesRes.value?.data?.count || coursesRes.value?.data?.length || 0,
        applications: applicationsRes.value?.data?.count || applicationsRes.value?.data?.length || 0,
        pendingFees: feesRes.value?.data?.count || feesRes.value?.data?.length || 0,
        libraryBooks: booksRes.value?.data?.count || booksRes.value?.data?.length || 0,
      })

      // Get recent applications
      if (applicationsRes.status === 'fulfilled') {
        const apps = applicationsRes.value.data.results || applicationsRes.value.data
        setRecentApplications(apps.slice(0, 5))
      }
    } catch (error) {
      console.error('Failed to fetch dashboard data:', error)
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
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
        <p className="text-gray-600">Overview of university operations</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <StatCard
          title="Total Students"
          value={stats.students}
          icon={UsersIcon}
          color="blue"
          link="/admin/users"
        />
        <StatCard
          title="Faculty Members"
          value={stats.faculty}
          icon={AcademicCapIcon}
          color="purple"
          link="/admin/users"
        />
        <StatCard
          title="Active Courses"
          value={stats.courses}
          icon={BookOpenIcon}
          color="green"
          link="/admin/courses"
        />
        <StatCard
          title="Pending Applications"
          value={stats.applications}
          icon={AcademicCapIcon}
          color="yellow"
          link="/admissions/status"
        />
        <StatCard
          title="Pending Fees"
          value={stats.pendingFees}
          icon={CurrencyDollarIcon}
          color="red"
          link="/admin/fees"
        />
        <StatCard
          title="Library Books"
          value={stats.libraryBooks}
          icon={BuildingLibraryIcon}
          color="indigo"
          link="/library"
        />
      </div>

      {/* Recent Applications */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Recent Applications</h2>
        
        {recentApplications.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="table-header">Applicant</th>
                  <th className="table-header">Program</th>
                  <th className="table-header">Status</th>
                  <th className="table-header">Applied</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {recentApplications.map((app) => (
                  <tr key={app.id}>
                    <td className="table-cell">{app.full_name}</td>
                    <td className="table-cell">{app.program_display}</td>
                    <td className="table-cell">
                      <span className={`badge badge-${getStatusColor(app.status)}`}>
                        {app.status_display}
                      </span>
                    </td>
                    <td className="table-cell">{new Date(app.created_at).toLocaleDateString()}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <p className="text-gray-500 text-center py-4">No recent applications</p>
        )}
      </div>

      {/* Quick Actions */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Quick Actions</h2>
        <div className="flex flex-wrap gap-3">
          <a href="/admin/users" className="btn-secondary">Manage Users</a>
          <a href="/admin/courses" className="btn-secondary">Manage Courses</a>
          <a href="/admin/fees" className="btn-secondary">Fee Structure</a>
          <a href="/library" className="btn-secondary">Library Catalog</a>
        </div>
      </div>
    </div>
  )
}

function StatCard({ title, value, icon: Icon, color, link }) {
  const colorClasses = {
    blue: 'bg-blue-50 text-blue-600',
    purple: 'bg-purple-50 text-purple-600',
    green: 'bg-green-50 text-green-600',
    yellow: 'bg-yellow-50 text-yellow-600',
    red: 'bg-red-50 text-red-600',
    indigo: 'bg-indigo-50 text-indigo-600',
  }

  return (
    <a href={link} className="card hover:shadow-md transition-shadow">
      <div className="flex items-center">
        <div className={`w-12 h-12 rounded-lg flex items-center justify-center mr-4 ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </a>
  )
}

function getStatusColor(status) {
  const colors = {
    draft: 'gray',
    submitted: 'blue',
    under_review: 'yellow',
    accepted: 'green',
    rejected: 'red',
  }
  return colors[status] || 'gray'
}
