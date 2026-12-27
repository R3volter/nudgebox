import { useState } from 'react'
import { Mail, FolderOpen, CheckSquare, Clock, Plus, Trash2, CheckCircle } from 'lucide-react'

const Reminders = () => {
  const [reminders, setReminders] = useState([
    { id: 1, title: 'Follow up with client meeting', date: '2024-12-28', time: '10:00', completed: false },
    { id: 2, title: 'Submit expense report', date: '2024-12-30', time: '17:00', completed: true },
    { id: 3, title: 'Review project proposal', date: '2024-12-29', time: '14:30', completed: false },
  ])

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
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
            <FolderOpen className="w-4 h-4" />
            <span className="font-medium">Documents</span>
          </button>
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
            <CheckSquare className="w-4 h-4" />
            <span className="font-medium">Tasks</span>
          </button>
          <div className="pt-4 mt-4 border-t">
            <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left bg-blue-50 text-blue-600">
              <Clock className="w-4 h-4" />
              <span className="font-medium">Reminders</span>
            </button>
          </div>
        </nav>
      </aside>

      {/* Main Content */}
      <main className="ml-64 p-8">
        <header className="flex items-center justify-between mb-8">
          <div>
            <h2 className="text-2xl font-bold text-gray-900">Reminders</h2>
            <p className="text-gray-500 mt-1">Set and manage your reminders</p>
          </div>
          <button className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
            <Plus className="w-4 h-4" />
            <span>New Reminder</span>
          </button>
        </header>

        {/* Reminders List */}
        <div className="space-y-3">
          {reminders.map((reminder) => (
            <div key={reminder.id} className={`bg-white rounded-lg shadow-sm border p-4 flex items-center justify-between ${reminder.completed ? 'opacity-60' : ''}`}>
              <div className="flex items-center space-x-4">
                <button
                  onClick={() => setReminders(reminders.map(r => r.id === reminder.id ? { ...r, completed: !r.completed } : r))}
                  className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ${reminder.completed ? 'bg-green-500 border-green-500' : 'border-gray-300 hover:border-blue-500'}`}
                >
                  {reminder.completed && <CheckCircle className="w-4 h-4 text-white" />}
                </button>
                <div>
                  <h3 className={`font-medium ${reminder.completed ? 'text-gray-400 line-through' : 'text-gray-900'}`}>{reminder.title}</h3>
                  <div className="flex items-center space-x-4 mt-1">
                    <span className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-gray-100 text-gray-600">
                      <Clock className="w-3 h-3 mr-1" />
                      {reminder.time} on {new Date(reminder.date).toLocaleDateString()}
                    </span>
                  </div>
                </div>
              </div>
              <button className="p-2 hover:bg-red-50 rounded text-gray-400 hover:text-red-500">
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          ))}
        </div>
      </main>
    </div>
  )
}

export default Reminders