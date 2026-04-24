import { useEffect, useState } from 'react'
import { useAuth } from '../../contexts/AuthContext'
import api from '../../services/api'
import { format } from 'date-fns'
import { UserIcon, EnvelopeIcon, PhoneIcon, AcademicCapIcon, CalendarIcon } from '@heroicons/react/24/outline'

export default function StudentProfile() {
  const { user } = useAuth()
  const [profile, setProfile] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchProfile()
  }, [])

  const fetchProfile = async () => {
    try {
      const response = await api.get('/auth/me/')
      setProfile(response.data)
    } catch (error) {
      console.error('Failed to fetch profile:', error)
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
    <div className="max-w-4xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">My Profile</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Profile Card */}
        <div className="md:col-span-1">
          <div className="card text-center">
            <div className="w-24 h-24 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl font-bold text-blue-600">
                {profile?.first_name?.[0]}{profile?.last_name?.[0]}
              </span>
            </div>
            <h2 className="text-xl font-semibold text-gray-900">{profile?.full_name}</h2>
            <p className="text-gray-500 capitalize mb-4">{profile?.role}</p>
            <div className="text-sm text-gray-600 space-y-2">
              <p className="flex items-center justify-center">
                <AcademicCapIcon className="w-4 h-4 mr-2" />
                Student ID: {profile?.student_profile?.student_id || 'N/A'}
              </p>
              <p className="flex items-center justify-center">
                <CalendarIcon className="w-4 h-4 mr-2" />
                Enrolled: {profile?.student_profile?.enrollment_date ? 
                  format(new Date(profile.student_profile.enrollment_date), 'MMM yyyy') : 'N/A'}
              </p>
            </div>
          </div>
        </div>

        {/* Details */}
        <div className="md:col-span-2">
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Personal Information</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <InfoField
                label="Username"
                value={profile?.username}
                icon={UserIcon}
              />
              <InfoField
                label="Email"
                value={profile?.email}
                icon={EnvelopeIcon}
              />
              <InfoField
                label="Phone"
                value={profile?.phone || 'Not provided'}
                icon={PhoneIcon}
              />
              <InfoField
                label="Date of Birth"
                value={profile?.date_of_birth ? format(new Date(profile.date_of_birth), 'MMM d, yyyy') : 'Not provided'}
                icon={CalendarIcon}
              />
            </div>
          </div>

          <div className="card mt-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">Academic Information</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="text-sm text-gray-500">Program</label>
                <p className="font-medium text-gray-900">{profile?.student_profile?.program || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-500">Department</label>
                <p className="font-medium text-gray-900">{profile?.student_profile?.department || 'N/A'}</p>
              </div>
              <div>
                <label className="text-sm text-gray-500">Status</label>
                <span className="badge badge-green capitalize">
                  {profile?.student_profile?.status || 'Active'}
                </span>
              </div>
              <div>
                <label className="text-sm text-gray-500">CGPA</label>
                <p className="font-medium text-gray-900">{profile?.student_profile?.gpa || 'N/A'}</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

function InfoField({ label, value, icon: Icon }) {
  return (
    <div>
      <label className="text-sm text-gray-500 flex items-center mb-1">
        <Icon className="w-4 h-4 mr-2" />
        {label}
      </label>
      <p className="font-medium text-gray-900">{value}</p>
    </div>
  )
}
