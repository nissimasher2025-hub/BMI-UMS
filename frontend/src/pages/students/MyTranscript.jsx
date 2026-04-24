import { useEffect, useState } from 'react'
import api from '../../services/api'
import { DocumentTextIcon, ArrowDownTrayIcon } from '@heroicons/react/24/outline'

export default function MyTranscript() {
  const [transcript, setTranscript] = useState(null)
  const [transcripts, setTranscripts] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchTranscript()
    fetchTranscripts()
  }, [])

  const fetchTranscript = async () => {
    try {
      const response = await api.get('/students/transcript/')
      setTranscript(response.data)
    } catch (error) {
      console.error('Failed to fetch transcript:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchTranscripts = async () => {
    try {
      const response = await api.get('/transcripts/my-transcripts/')
      setTranscripts(response.data.transcripts || [])
    } catch (error) {
      console.error('Failed to fetch transcripts:', error)
    }
  }

  const handleDownload = async (transcriptId) => {
    try {
      const response = await api.get(`/transcripts/transcripts/${transcriptId}/download/`, {
        responseType: 'blob'
      })
      
      const url = window.URL.createObjectURL(new Blob([response.data]))
      const link = document.createElement('a')
      link.href = url
      link.setAttribute('download', `transcript-${transcriptId}.pdf`)
      document.body.appendChild(link)
      link.click()
      link.remove()
    } catch (error) {
      alert('Failed to download transcript')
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
        <h1 className="text-2xl font-bold text-gray-900">My Transcript</h1>
        <p className="text-gray-600">View your academic records and download transcripts</p>
      </div>

      {/* Student Info */}
      {transcript?.student && (
        <div className="card mb-6">
          <div className="flex items-center gap-4 mb-4">
            <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center">
              <DocumentTextIcon className="w-8 h-8 text-blue-600" />
            </div>
            <div>
              <h2 className="text-xl font-semibold text-gray-900">{transcript.student.name}</h2>
              <p className="text-gray-600">{transcript.student.program}</p>
              <p className="text-sm text-gray-500">{transcript.student.department}</p>
            </div>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-sm text-gray-500">Student ID</p>
              <p className="font-semibold">{transcript.student.id}</p>
            </div>
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-sm text-gray-500">Cumulative GPA</p>
              <p className="font-semibold text-blue-600">{transcript.cumulative_gpa || 'N/A'}</p>
            </div>
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-sm text-gray-500">Total Credits</p>
              <p className="font-semibold">{transcript.semesters?.reduce((acc, s) => acc + (s.total_credits || 0), 0) || 0}</p>
            </div>
            <div className="bg-gray-50 p-3 rounded-lg">
              <p className="text-sm text-gray-500">Semesters</p>
              <p className="font-semibold">{transcript.semesters?.length || 0}</p>
            </div>
          </div>
        </div>
      )}

      {/* Available Transcripts */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Available Transcripts</h2>
        
        {transcripts.length > 0 ? (
          <div className="space-y-3">
            {transcripts.map((t) => (
              <div key={t.id} className="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
                <div>
                  <p className="font-medium text-gray-900">Transcript #{t.transcript_number}</p>
                  <p className="text-sm text-gray-500">{t.academic_year} • {t.semester || 'Full Year'}</p>
                  <div className="flex items-center gap-2 mt-1">
                    <span className="badge badge-green">{t.status_display}</span>
                    {t.cgpa && <span className="text-sm text-gray-600">CGPA: {t.cgpa}</span>}
                  </div>
                </div>
                {t.pdf_file && (
                  <button
                    onClick={() => handleDownload(t.id)}
                    className="btn-secondary flex items-center"
                  >
                    <ArrowDownTrayIcon className="w-4 h-4 mr-2" />
                    Download
                  </button>
                )}
              </div>
            ))}
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <DocumentTextIcon className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No official transcripts available yet</p>
            <p className="text-sm">Contact the registrar office to request one</p>
          </div>
        )}
      </div>
    </div>
  )
}
