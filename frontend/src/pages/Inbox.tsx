import { useState } from 'react'
import { Plus, Archive, Mail, FileText, Image } from 'lucide-react'

interface InboxItem {
  id: number
  title: string
  content?: string
  type: 'text' | 'image' | 'url' | 'file'
  date: string
  isRead: boolean
}

const Inbox = () => {
  const [items, setItems] = useState<InboxItem[]>([
    { id: 1, title: 'Meeting notes - Q4 review', type: 'text', date: '2024-12-27', isRead: false },
    { id: 2, title: 'Product roadmap update', type: 'file', date: '2024-12-26', isRead: true },
    { id: 3, title: 'Team photo from offsite', type: 'image', date: '2024-12-25', isRead: false },
  ])

  const handleArchive = (id: number) => {
    setItems(items.map(item => item.id === id ? {...item, isRead: true} : item))
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <aside className="fixed left-0 top-0 h-full w-64 bg-white border-r shadow-sm">
        <div className="p-6 border-b">
          <h1 className="text-xl font-bold text-gray-900">Nudgebox</h1>
        </div>
        <nav className="p-4 space-y-2">
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left bg-blue-50 text-blue-600">
            <Mail className="w-4 h-4" />
            <span className="font-medium">Inbox</span>
          </button>
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
            <FileText className="w-4 h-4" />
            <span className="font-medium">Documents</span>
          </button>
          <div className="pt-4 mt-4 border-t">
            <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
              <Image className="w-4 h-4" />
              <span className="font-medium">Photos</span>
            </button>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="ml-64 p-8">
        <header className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Inbox</h2>
            <p className="text-gray-500 mt-1">{items.filter(i => !i.isRead).length} items pending processing</p>
          </div>
          <button className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
            <Plus className="w-4 h-4" />
            <span>Add Item</span>
          </button>
        </header>

        {/* Inbox Items */}
        <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
          {items.map((item) => (
            <div key={item.id} className={`p-4 border-b last:border-0 hover:bg-gray-50 transition-colors ${!item.isRead ? 'bg-blue-50/30' : ''}`}>
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h3 className={`font-medium ${!item.isRead ? 'text-gray-900' : 'text-gray-700'}`}>{item.title}</h3>
                  <p className="text-sm text-gray-500 mt-1">{new Date(item.date).toLocaleDateString()}</p>
                </div>
                <div className="flex items-center space-x-2">
                  <span className={`px-2 py-1 rounded text-xs font-medium ${
                    item.type === 'text' ? 'bg-blue-100 text-blue-700' :
                    item.type === 'image' ? 'bg-purple-100 text-purple-700' :
                    'bg-green-100 text-green-700'
                  }`}>
                    {item.type.toUpperCase()}
                  </span>
                  <button onClick={() => handleArchive(item.id)} className="p-2 hover:bg-gray-200 rounded">
                    <Archive className="w-4 h-4 text-gray-500" />
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default Inbox
