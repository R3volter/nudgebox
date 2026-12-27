import { useState } from 'react'
import { Mail, FolderOpen, Upload, FileText, Image as ImageIcon } from 'lucide-react'

const Documents = () => {
  const [searchQuery, setSearchQuery] = useState('')
  
  const documents = [
    { id: 1, name: 'financial_report_q4.pdf', type: 'file', size: '2.3 MB', date: '2024-12-27' },
    { id: 2, name: 'project_timeline.docx', type: 'file', size: '856 KB', date: '2024-12-26' },
    { id: 3, name: 'team_photo_group.jpg', type: 'image', size: '1.2 MB', date: '2024-12-25' },
  ]

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r shadow-sm">
        <div className="p-6 border-b">
          <h1 className="text-xl font-bold text-gray-900">Nudgebox</h1>
        </div>
        <nav className="p-4 space-y-2">
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
            <Mail className="w-4 h-4" />
            <span className="font-medium">Inbox</span>
          </button>
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left bg-blue-50 text-blue-600">
            <FolderOpen className="w-4 h-4" />
            <span className="font-medium">Documents</span>
          </button>
          <div className="pt-4 mt-4 border-t">
            <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
              <ImageIcon className="w-4 h-4" />
              <span className="font-medium">Photos</span>
            </button>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="ml-64 p-8">
        <header className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Documents</h2>
            <p className="text-gray-500 mt-1">Browse and manage your documents</p>
          </div>
          <div className="flex items-center space-x-4">
            <button className="p-2 hover:bg-gray-200 rounded-lg">
              <Upload className="w-5 h-5 text-gray-600" />
            </button>
            <input
              type="text"
              placeholder="Search documents..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="px-4 py-2 border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 w-64"
            />
          </div>
        </header>

        {/* Documents Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {documents.map((doc) => (
            <div key={doc.id} className="bg-white rounded-lg shadow-sm border p-6 hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-start justify-between">
                <div className="p-3 bg-blue-50 rounded-lg">
                  {doc.type === 'image' ? (
                    <ImageIcon className="w-6 h-6 text-purple-600" />
                  ) : (
                    <FileText className="w-6 h-6 text-blue-600" />
                  )}
                </div>
                <span className="text-xs text-gray-400">{new Date(doc.date).toLocaleDateString()}</span>
              </div>
              <h3 className="mt-4 font-medium text-gray-900 truncate">{doc.name}</h3>
              <p className="text-sm text-gray-500 mt-1">{doc.size}</p>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default Documents