import { useEffect, useState } from 'react'
import api from '../../services/api'
import { BookOpenIcon, MagnifyingGlassIcon, BookmarkIcon } from '@heroicons/react/24/outline'

export default function LibraryCatalog() {
  const [books, setBooks] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [category, setCategory] = useState('')

  useEffect(() => {
    fetchBooks()
  }, [])

  const fetchBooks = async () => {
    try {
      const response = await api.get('/library/books/')
      setBooks(response.data.results || response.data)
    } catch (error) {
      console.error('Failed to fetch books:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleBorrow = async (bookId) => {
    try {
      await api.post('/library/borrows/', { book: bookId })
      alert('Borrow request submitted successfully!')
      fetchBooks()
    } catch (error) {
      alert(error.response?.data?.detail || 'Failed to borrow book')
    }
  }

  const filteredBooks = books.filter(book => {
    const matchesSearch = book.title.toLowerCase().includes(searchTerm.toLowerCase()) ||
                         book.author.toLowerCase().includes(searchTerm.toLowerCase())
    const matchesCategory = category ? book.category === category : true
    return matchesSearch && matchesCategory
  })

  const categories = [
    { value: '', label: 'All Categories' },
    { value: 'textbook', label: 'Textbooks' },
    { value: 'reference', label: 'Reference Books' },
    { value: 'journal', label: 'Journals' },
    { value: 'ebook', label: 'E-Books' },
    { value: 'novel', label: 'Fiction' },
  ]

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
        <h1 className="text-2xl font-bold text-gray-900">Library Catalog</h1>
        <p className="text-gray-600">Browse and borrow books from our collection</p>
      </div>

      {/* Search & Filter */}
      <div className="card mb-6">
        <div className="flex flex-col md:flex-row gap-4">
          <div className="flex-1 relative">
            <MagnifyingGlassIcon className="absolute left-3 top-1/2 -translate-y-1/2 w-5 h-5 text-gray-400" />
            <input
              type="text"
              placeholder="Search by title or author..."
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              className="input-field pl-10"
            />
          </div>
          <select
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="input-field md:w-48"
          >
            {categories.map(cat => (
              <option key={cat.value} value={cat.value}>{cat.label}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Books Grid */}
      {filteredBooks.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {filteredBooks.map((book) => (
            <BookCard key={book.id} book={book} onBorrow={() => handleBorrow(book.id)} />
          ))}
        </div>
      ) : (
        <div className="card text-center py-12">
          <BookOpenIcon className="w-16 h-16 mx-auto text-gray-300 mb-4" />
          <h3 className="text-lg font-semibold text-gray-900 mb-2">No Books Found</h3>
          <p className="text-gray-600">Try adjusting your search criteria.</p>
        </div>
      )}
    </div>
  )
}

function BookCard({ book, onBorrow }) {
  const isAvailable = book.available_copies > 0 && book.status === 'available'

  return (
    <div className="card hover:shadow-md transition-shadow">
      <div className="flex items-start gap-4">
        <div className="w-20 h-28 bg-gray-200 rounded-lg flex items-center justify-center flex-shrink-0">
          {book.cover_image ? (
            <img src={book.cover_image} alt={book.title} className="w-full h-full object-cover rounded-lg" />
          ) : (
            <BookOpenIcon className="w-8 h-8 text-gray-400" />
          )}
        </div>
        <div className="flex-1 min-w-0">
          <h3 className="font-semibold text-gray-900 truncate">{book.title}</h3>
          <p className="text-sm text-gray-500 mb-2">{book.author}</p>
          <span className="badge badge-gray text-xs mb-2">{book.category_display}</span>
          <p className="text-sm text-gray-600 mt-2">
            Available: {book.available_copies}/{book.total_copies} copies
          </p>
        </div>
      </div>

      <div className="mt-4 pt-4 border-t border-gray-200">
        {isAvailable ? (
          <button
            onClick={onBorrow}
            className="w-full btn-secondary flex items-center justify-center"
          >
            <BookmarkIcon className="w-4 h-4 mr-2" />
            Borrow Book
          </button>
        ) : (
          <button
            disabled
            className="w-full px-4 py-2 bg-gray-100 text-gray-400 rounded-lg font-medium cursor-not-allowed"
          >
            Not Available
          </button>
        )}
      </div>
    </div>
  )
}
