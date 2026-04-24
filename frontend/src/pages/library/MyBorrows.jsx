import { useEffect, useState } from 'react'
import api from '../../services/api'
import { format } from 'date-fns'
import { BookOpenIcon, ArrowPathIcon, ExclamationCircleIcon } from '@heroicons/react/24/outline'

export default function MyBorrows() {
  const [borrows, setBorrows] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchBorrows()
  }, [])

  const fetchBorrows = async () => {
    try {
      const response = await api.get('/library/borrows/')
      setBorrows(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch borrows:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleRenew = async (borrowId) => {
    try {
      await api.post(`/library/borrows/${borrowId}/renew/`)
      alert('Book renewed successfully!')
      fetchBorrows()
    } catch (error) {
      alert(error.response?.data?.error || 'Failed to renew book')
    }
  }

  const getStatusBadge = (status) => {
    const badges = {
      borrowed: 'badge-blue',
      renewed: 'badge-green',
      overdue: 'badge-red',
      requested: 'badge-yellow',
      returned: 'badge-gray',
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
        <h1 className="text-2xl font-bold text-gray-900">My Borrows</h1>
        <p className="text-gray-600">Manage your borrowed books</p>
      </div>

      {borrows.length > 0 ? (
        <div className="space-y-4">
          {borrows.map((borrow) => (
            <BorrowCard key={borrow.id} borrow={borrow} onRenew={() => handleRenew(borrow.id)} />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <BookOpenIcon className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No Active Borrows</h3>
          <p className="text-gray-600">You haven't borrowed any books yet.</p>
        </div>
      )}
    </div>
  )
}

function BorrowCard({ borrow, onRenew }) {
  const book = borrow.book_details || {}
  const isActive = ['borrowed', 'renewed'].includes(borrow.status)
  const isOverdue = borrow.is_overdue
  const canRenew = isActive && borrow.renewal_count < borrow.max_renewals

  return (
    <div className={`card ${isOverdue ? 'border-red-300' : ''}`}>
      <div className="flex flex-col md:flex-row md:items-center gap-4">
        <div className="w-16 h-20 bg-gray-200 rounded-lg flex items-center justify-center flex-shrink-0">
          <BookOpenIcon className="w-6 h-6 text-gray-400" />
        </div>
        
        <div className="flex-1">
          <h3 className="font-semibold text-gray-900">{book.title || 'Book Title'}</h3>
          <p className="text-sm text-gray-500">{book.author || 'Author'}</p>
          
          <div className="flex flex-wrap items-center gap-4 mt-2 text-sm">
            <span className={`badge ${getStatusBadge(borrow.status)}`}>
              {borrow.status_display}
            </span>
            
            {isOverdue && (
              <span className="flex items-center text-red-600">
                <ExclamationCircleIcon className="w-4 h-4 mr-1" />
                Overdue - Fine: ${borrow.fine_amount}
              </span>
            )}
          </div>
        </div>

        <div className="text-sm text-gray-600 space-y-1">
          <p>Borrowed: {borrow.borrowed_at ? format(new Date(borrow.borrowed_at), 'MMM d, yyyy') : 'N/A'}</p>
          <p>Due Date: {borrow.due_date ? format(new Date(borrow.due_date), 'MMM d, yyyy') : 'N/A'}</p>
          <p>Renewals: {borrow.renewal_count}/{borrow.max_renewals}</p>
        </div>

        {canRenew && (
          <button
            onClick={onRenew}
            className="btn-secondary flex items-center whitespace-nowrap"
          >
            <ArrowPathIcon className="w-4 h-4 mr-2" />
            Renew
          </button>
        )}
      </div>
    </div>
  )
}
