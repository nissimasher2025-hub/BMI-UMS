import { useEffect, useState } from 'react'
import api from '../../services/api'
import { ClockIcon, MapPinIcon, UserIcon } from '@heroicons/react/24/outline'

const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

export default function MyTimetable() {
  const [schedules, setSchedules] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchTimetable()
  }, [])

  const fetchTimetable = async () => {
    try {
      const response = await api.get('/courses/timetable/')
      setSchedules(response.data)
    } catch (error) {
      console.error('Failed to fetch timetable:', error)
    } finally {
      setLoading(false)
    }
  }

  const getSchedulesForDay = (day) => {
    return schedules.filter(s => s.day_display === day).sort((a, b) => {
      return a.start_time.localeCompare(b.start_time)
    })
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
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">My Timetable</h1>
        <p className="text-gray-600">View your weekly class schedule</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-7 gap-4">
        {DAYS.map((day) => {
          const daySchedules = getSchedulesForDay(day)
          
          return (
            <div key={day} className="card">
              <h3 className="font-semibold text-gray-900 mb-4 pb-2 border-b border-gray-200">
                {day.slice(0, 3)}
              </h3>
              
              <div className="space-y-3">
                {daySchedules.length > 0 ? (
                  daySchedules.map((schedule) => (
                    <ScheduleCard key={schedule.id} schedule={schedule} />
                  ))
                ) : (
                  <p className="text-sm text-gray-400 text-center py-4">No classes</p>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

function ScheduleCard({ schedule }) {
  const course = schedule.course_details || {}
  
  return (
    <div className="bg-blue-50 p-3 rounded-lg">
      <p className="font-medium text-gray-900 text-sm">{course.name || 'Course'}</p>
      <p className="text-xs text-gray-600 mb-2">{course.code || schedule.course}</p>
      
      <div className="space-y-1 text-xs text-gray-600">
        <div className="flex items-center">
          <ClockIcon className="w-3 h-3 mr-1" />
          {schedule.start_time?.slice(0, 5)} - {schedule.end_time?.slice(0, 5)}
        </div>
        <div className="flex items-center">
          <MapPinIcon className="w-3 h-3 mr-1" />
          {schedule.room || 'TBA'}
        </div>
      </div>
    </div>
  )
}
