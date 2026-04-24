import { useEffect, useState } from 'react'
import api from '../../services/api'
import { BookOpenIcon, ClockIcon, AcademicCapIcon } from '@heroicons/react/24/outline'

export default function MyCourses() {
  const [enrollments, setEnrollments] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchEnrollments()
  }, [])

  const fetchEnrollments = async () => {
    try {
      const response = await api.get('/students/enrollments/')
      setEnrollments(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch enrollments:', error)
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
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">My Courses</h1>
          <p className="text-gray-600">View your enrolled courses and progress</p>
        </div>
      </div>

      {enrollments.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {enrollments.map((enrollment) => (
            <CourseCard key={enrollment.id} enrollment={enrollment} />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <BookOpenIcon className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No Courses Enrolled</h3>
          <p className="text-gray-600">You haven't enrolled in any courses yet.</p>
        </div>
      )}
    </div>
  )
}

function CourseCard({ enrollment }) {
  const course = enrollment.course_details || {}
  const hasGrade = enrollment.grade

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start justify-between mb-4">
        <div className="w-12 h-12 bg-blue-100 rounded-lg flex items-center justify-center">
          <BookOpenIcon className="w-6 h-6 text-blue-600" />
        </div>
        {hasGrade ? (
          <span className="badge badge-green text-lg font-semibold">{enrollment.grade}</span>
        ) : (
          <span className="badge badge-yellow">In Progress</span>
        )}
      </div>

      <h3 className="text-lg font-semibold text-gray-900 mb-1">{course.name || 'Course Name'}</h3>
      <p className="text-sm text-gray-500 mb-4">{course.code || enrollment.course}</p>

      <div className="space-y-2 text-sm">
        <div className="flex items-center text-gray-600">
          <AcademicCapIcon className="w-4 h-4 mr-2" />
          <span>{course.credits || 3} Credits</span>
        </div>
        <div className="flex items-center text-gray-600">
          <ClockIcon className="w-4 h-4 mr-2" />
          <span>{enrollment.semester} {enrollment.year}</span>
        </div>
      </div>

      {enrollment.grade_points && (
        <div className="mt-4 pt-4 border-t border-gray-200">
          <div className="flex justify-between items-center">
            <span className="text-sm text-gray-600">Grade Points</span>
            <span className="font-semibold text-gray-900">{enrollment.grade_points}</span>
          </div>
        </div>
      )}
    </div>
  )
}
