import { useEffect, useState } from 'react'
import api from '../../services/api'
import { CurrencyDollarIcon, PlusIcon } from '@heroicons/react/24/outline'

export default function FeeStructure() {
  const [feeStructures, setFeeStructures] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchFeeStructures()
  }, [])

  const fetchFeeStructures = async () => {
    try {
      const response = await api.get('/finance/structures/')
      setFeeStructures(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch fee structures:', error)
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
          <h1 className="text-2xl font-bold text-gray-900">Fee Structure</h1>
          <p className="text-gray-600">Manage fee structures for different programs</p>
        </div>
        <button className="btn-primary flex items-center">
          <PlusIcon className="w-5 h-5 mr-2" />
          Add Fee Structure
        </button>
      </div>

      <div className="card">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-200">
                <th className="table-header">Program</th>
                <th className="table-header">Semester</th>
                <th className="table-header">Academic Year</th>
                <th className="table-header">Tuition Fee</th>
                <th className="table-header">Other Fees</th>
                <th className="table-header">Total</th>
                <th className="table-header">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-200">
              {feeStructures.map((fee) => (
                <tr key={fee.id}>
                  <td className="table-cell font-medium">{fee.program}</td>
                  <td className="table-cell">{fee.semester}</td>
                  <td className="table-cell">{fee.academic_year}</td>
                  <td className="table-cell">${fee.tuition_fee}</td>
                  <td className="table-cell">
                    ${parseFloat(fee.registration_fee) + parseFloat(fee.examination_fee) + parseFloat(fee.library_fee) + parseFloat(fee.laboratory_fee) + parseFloat(fee.other_fees)}
                  </td>
                  <td className="table-cell font-semibold">${fee.total_fee}</td>
                  <td className="table-cell">
                    <span className={`badge ${fee.is_active ? 'badge-green' : 'badge-gray'}`}>
                      {fee.is_active ? 'Active' : 'Inactive'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}
