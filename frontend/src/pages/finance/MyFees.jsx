import { useEffect, useState } from 'react'
import api from '../../services/api'
import { format } from 'date-fns'
import { CurrencyDollarIcon, CheckCircleIcon, ExclamationCircleIcon } from '@heroicons/react/24/outline'

export default function MyFees() {
  const [fees, setFees] = useState([])
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchFees()
    fetchSummary()
  }, [])

  const fetchFees = async () => {
    try {
      const response = await api.get('/finance/student-fees/')
      setFees(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch fees:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchSummary = async () => {
    try {
      const response = await api.get('/finance/summary/')
      setSummary(response.data)
    } catch (error) {
      console.error('Failed to fetch fee summary:', error)
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      paid: 'badge-green',
      pending: 'badge-yellow',
      partial: 'badge-blue',
      overdue: 'badge-red',
    }
    return badges[status] || 'badge-gray'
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
        <h1 className="text-2xl font-bold text-gray-900">My Fees</h1>
        <p className="text-gray-600">View and manage your fee payments</p>
      </div>

      {/* Summary Cards */}
      {summary && (
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <SummaryCard
            title="Total Due"
            value={`$${summary.total_due?.toFixed(2) || '0.00'}`}
            icon={CurrencyDollarIcon}
            color="red"
          />
          <SummaryCard
            title="Total Paid"
            value={`$${summary.total_paid?.toFixed(2) || '0.00'}`}
            icon={CheckCircleIcon}
            color="green"
          />
          <SummaryCard
            title="Balance"
            value={`$${summary.total_balance?.toFixed(2) || '0.00'}`}
            icon={CurrencyDollarIcon}
            color="blue"
          />
          <SummaryCard
            title="Pending"
            value={summary.pending_count || 0}
            icon={ExclamationCircleIcon}
            color="yellow"
          />
        </div>
      )}

      {/* Fees List */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Fee Details</h2>
        
        {fees.length > 0 ? (
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="table-header">Fee Structure</th>
                  <th className="table-header">Amount Due</th>
                  <th className="table-header">Amount Paid</th>
                  <th className="table-header">Balance</th>
                  <th className="table-header">Due Date</th>
                  <th className="table-header">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {fees.map((fee) => (
                  <tr key={fee.id}>
                    <td className="table-cell">
                      <div>
                        <p className="font-medium">{fee.fee_structure?.program || 'Program Fee'}</p>
                        <p className="text-sm text-gray-500">{fee.fee_structure?.semester} {fee.fee_structure?.academic_year}</p>
                      </div>
                    </td>
                    <td className="table-cell">${fee.amount_due}</td>
                    <td className="table-cell">${fee.amount_paid}</td>
                    <td className="table-cell font-semibold">${fee.balance}</td>
                    <td className="table-cell">
                      {format(new Date(fee.due_date), 'MMM d, yyyy')}
                    </td>
                    <td className="table-cell">
                      <span className={`badge ${getStatusBadge(fee.status)}`}>
                        {fee.status_display}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : (
          <div className="text-center py-8 text-gray-500">
            <CurrencyDollarIcon className="w-12 h-12 mx-auto mb-3 text-gray-300" />
            <p>No fee records found</p>
          </div>
        )}
      </div>
    </div>
  )
}

function SummaryCard({ title, value, icon: Icon, color }) {
  const colorClasses = {
    red: 'bg-red-50 text-red-600',
    green: 'bg-green-50 text-green-600',
    blue: 'bg-blue-50 text-blue-600',
    yellow: 'bg-yellow-50 text-yellow-600',
  }

  return (
    <div className="card">
      <div className="flex items-center">
        <div className={`w-12 h-12 rounded-lg flex items-center justify-center mr-4 ${colorClasses[color]}`}>
          <Icon className="w-6 h-6" />
        </div>
        <div>
          <p className="text-sm text-gray-500">{title}</p>
          <p className="text-2xl font-bold text-gray-900">{value}</p>
        </div>
      </div>
    </div>
  )
}
