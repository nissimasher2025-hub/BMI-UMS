import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../../services/api'

const PROGRAMS = [
  { value: 'bsc_cs', label: 'B.Sc. Computer Science' },
  { value: 'bse_eng', label: 'B.Sc. Software Engineering' },
  { value: 'bsc_it', label: 'B.Sc. Information Technology' },
  { value: 'bsc_ds', label: 'B.Sc. Data Science' },
  { value: 'bsc_ai', label: 'B.Sc. Artificial Intelligence' },
  { value: 'bcom', label: 'B.Com. Business Administration' },
  { value: 'bba', label: 'BBA - Bachelor of Business Administration' },
  { value: 'bsc_bio', label: 'B.Sc. Biotechnology' },
  { value: 'bsc_math', label: 'B.Sc. Mathematics' },
  { value: 'ba_english', label: 'B.A. English Literature' },
]

const SEMESTERS = ['Fall', 'Spring', 'Summer']

export default function Apply() {
  const [formData, setFormData] = useState({
    full_name: '',
    email: '',
    phone: '',
    date_of_birth: '',
    address: '',
    program: '',
    intake_semester: 'Fall',
    intake_year: new Date().getFullYear(),
    previous_school: '',
    previous_gpa: '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)
  
  const navigate = useNavigate()

  const handleSubmit = async (e) => {
    e.preventDefault()
    setLoading(true)
    setError('')

    try {
      await api.post('/admissions/applications/', formData)
      setSuccess(true)
      setTimeout(() => {
        navigate('/admissions/status')
      }, 2000)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to submit application')
    } finally {
      setLoading(false)
    }
  }

  if (success) {
    return (
      <div className="card text-center py-12">
        <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
          <svg className="w-8 h-8 text-green-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
          </svg>
        </div>
        <h2 className="text-2xl font-bold text-gray-900 mb-2">Application Submitted!</h2>
        <p className="text-gray-600">Redirecting to application status...</p>
      </div>
    )
  }

  return (
    <div className="max-w-3xl mx-auto">
      <h1 className="text-2xl font-bold text-gray-900 mb-2">Apply for Admission</h1>
      <p className="text-gray-600 mb-6">Fill in your details to apply for a program at BMI University</p>

      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-red-600 text-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="card space-y-6">
        {/* Personal Information */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Personal Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name *</label>
              <input
                type="text"
                required
                value={formData.full_name}
                onChange={(e) => setFormData({ ...formData, full_name: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email *</label>
              <input
                type="email"
                required
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input
                type="tel"
                value={formData.phone}
                onChange={(e) => setFormData({ ...formData, phone: e.target.value })}
                className="input-field"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Date of Birth *</label>
              <input
                type="date"
                required
                value={formData.date_of_birth}
                onChange={(e) => setFormData({ ...formData, date_of_birth: e.target.value })}
                className="input-field"
              />
            </div>
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Address</label>
              <textarea
                rows={3}
                value={formData.address}
                onChange={(e) => setFormData({ ...formData, address: e.target.value })}
                className="input-field"
              />
            </div>
          </div>
        </div>

        {/* Program Information */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Program Information</h3>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">Program *</label>
              <select
                required
                value={formData.program}
                onChange={(e) => setFormData({ ...formData, program: e.target.value })}
                className="input-field"
              >
                <option value="">Select a program</option>
                {PROGRAMS.map((p) => (
                  <option key={p.value} value={p.value}>{p.label}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Intake Year *</label>
              <input
                type="number"
                required
                value={formData.intake_year}
                onChange={(e) => setFormData({ ...formData, intake_year: parseInt(e.target.value) })}
                className="input-field"
                min={2024}
                max={2030}
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Intake Semester *</label>
              <select
                required
                value={formData.intake_semester}
                onChange={(e) => setFormData({ ...formData, intake_semester: e.target.value })}
                className="input-field"
              >
                {SEMESTERS.map((s) => (
                  <option key={s} value={s}>{s}</option>
                ))}
              </select>
            </div>
          </div>
        </div>

        {/* Academic Background */}
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Academic Background</h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Previous School</label>
              <input
                type="text"
                value={formData.previous_school}
                onChange={(e) => setFormData({ ...formData, previous_school: e.target.value })}
                className="input-field"
                placeholder="Name of your previous institution"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Previous GPA</label>
              <input
                type="number"
                step="0.01"
                min="0"
                max="4"
                value={formData.previous_gpa}
                onChange={(e) => setFormData({ ...formData, previous_gpa: e.target.value })}
                className="input-field"
                placeholder="e.g., 3.50"
              />
            </div>
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          className="w-full btn-primary py-3 flex items-center justify-center"
        >
          {loading ? (
            <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"></div>
          ) : (
            'Submit Application'
          )}
        </button>
      </form>
    </div>
  )
}
