import { useEffect, useState } from 'react'
import api from '../../services/api'
import { format } from 'date-fns'
import { DocumentTextIcon, ClockIcon, CheckCircleIcon, XCircleIcon } from '@heroicons/react/24/outline'

const STATUS_CONFIG = {
  draft: { label: 'Draft', color: 'gray', icon: DocumentTextIcon },
  submitted: { label: 'Submitted', color: 'blue', icon: ClockIcon },
  under_review: { label: 'Under Review', color: 'yellow', icon: ClockIcon },
  interview_scheduled: { label: 'Interview Scheduled', color: 'purple', icon: ClockIcon },
  accepted: { label: 'Accepted', color: 'green', icon: CheckCircleIcon },
  rejected: { label: 'Rejected', color: 'red', icon: XCircleIcon },
  waitlisted: { label: 'Waitlisted', color: 'orange', icon: ClockIcon },
}

export default function ApplicationStatus() {
  const [applications, setApplications] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchApplications()
  }, [])

  const fetchApplications = async () => {
    try {
      const response = await api.get('/admissions/applications/')
      setApplications(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch applications:', error)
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
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Application Status</h1>
        <p className="text-gray-600">Track your admission applications</p>
      </div>

      {applications.length > 0 ? (
        <div className="space-y-4">
          {applications.map((app) => {
            const status = STATUS_CONFIG[app.status] || STATUS_CONFIG.draft
            const StatusIcon = status.icon
            
            return (
              <div key={app.id} className="card">
                <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
                  <div className="flex items-start gap-4">
                    <div className={`w-12 h-12 bg-${status.color}-100 rounded-lg flex items-center justify-center flex-shrink-0`}>
                      <StatusIcon className={`w-6 h-6 text-${status.color}-600`} />
                    </div>
                    <div>
                      <h3 className="font-semibold text-gray-900">{app.program_display}</h3>
                      <p className="text-sm text-gray-500">{app.intake_semester} {app.intake_year}</p>
                      <div className="flex items-center gap-2 mt-2">
                        <span className={`badge badge-${status.color}`}>{status.label}</span>
                        {app.submitted_at && (
                          <span className="text-xs text-gray-500">
                            Submitted {format(new Date(app.submitted_at), 'MMM d, yyyy')}
                          </span>
                        )}
                      </div>
                    </div>
                  </div>
                  
                  <div className="text-sm text-gray-600 md:text-right">
                    <p>Application #{app.id}</p>
                    <p>Applied on {format(new Date(app.created_at), 'MMM d, yyyy')}</p>
                  </div>
                </div>

                {app.decision_notes && (
                  <div className="mt-4 p-3 bg-gray-50 rounded-lg">
                    <p className="text-sm font-medium text-gray-700">Decision Notes:</p>
                    <p className="text-sm text-gray-600">{app.decision_notes}</p>
                  </div>
                )}

                {app.interview_date && (
                  <div className="mt-4 p-3 bg-purple-50 rounded-lg">
                    <p className="text-sm font-medium text-purple-700">Interview Scheduled:</p>
                    <p className="text-sm text-purple-600">
                      {format(new Date(app.interview_date), 'MMMM d, yyyy h:mm a')}
                    </p>
                  </div>
                )}

                {app.status === 'draft' && (
                  <div className="mt-4 flex gap-2">
                    <button className="btn-primary text-sm">Submit Application</button>
                    <button className="btn-secondary text-sm">Edit</button>
                  </div>
                )}
              </div>
            )
          })}
        </div>
      ) : (
        <div className="card text-center py-12">
          <DocumentTextIcon className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No Applications Yet</h3>
          <p className="text-gray-600 mb-4">You haven't submitted any admission applications.</p>
          <a href="/admissions/apply" className="btn-primary">Apply Now</a>
        </div>
      )}
    </div>
  )
}
