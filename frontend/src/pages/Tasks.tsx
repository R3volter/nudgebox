import { useState } from 'react'
import { Mail, FolderOpen, CheckSquare, Plus, Filter, Calendar, Clock } from 'lucide-react'

const Tasks = () => {
  const [filter, setFilter] = useState('all') // all, active, completed
  
  const tasks = [
    { id: 1, title: 'Review budget proposal', status: 'active', priority: 'high', dueDate: '2024-12-27' },
    { id: 2, title: 'Complete quarterly report', status: 'active', priority: 'medium', dueDate: '2024-12-30' },
    { id: 3, title: 'Prepare presentation for stakeholders', status: 'completed', priority: 'high', dueDate: '2024-12-25' },
    { id: 4, title: 'Schedule team meeting', status: 'active', priority: 'low', dueDate: '2024-12-28' },
  ]

  const filteredTasks = filter === 'all' ? tasks : tasks.filter(t => t.status === filter)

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
          <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left bg-blue-50 text-blue-600">
            <CheckSquare className="w-4 h-4" />
            <span className="font-medium">Tasks</span>
          </button>
          <div className="pt-4 mt-4 border-t">
            <button className="w-full flex items-center space-x-3 px-4 py-3 rounded-lg text-left text-gray-700 hover:bg-gray-50">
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
            <h2 className="text-2xl font-bold text-gray-900">Tasks</h2>
            <p className="text-gray-500 mt-1">{filteredTasks.filter(t => t.status === 'active').length} active tasks</p>
          </div>
          <button className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
            <Plus className="w-4 h-4" />
            <span>New Task</span>
          </button>
        </header>

        {/* Filter Tabs */}
        <div className="flex items-center space-x-4 mb-6">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg text-sm font-medium ${filter === 'all' ? 'bg-white shadow-sm border' : 'text-gray-500 hover:bg-gray-100'}`}
          >
            All Tasks
          </button>
          <button
            onClick={() => setFilter('active')}
            className={`px-4 py-2 rounded-lg text-sm font-medium ${filter === 'active' ? 'bg-white shadow-sm border' : 'text-gray-500 hover:bg-gray-100'}`}
          >
            Active
          </button>
          <button
            onClick={() => setFilter('completed')}
            className={`px-4 py-2 rounded-lg text-sm font-medium ${filter === 'completed' ? 'bg-white shadow-sm border' : 'text-gray-500 hover:bg-gray-100'}`}
          >
            Completed
          </button>
        </div>

        {/* Tasks List */}
        <div className="space-y-3">
          {filteredTasks.map((task) => (
            <div key={task.id} className={`bg-white rounded-lg shadow-sm border p-4 ${task.priority === 'high' ? 'border-l-4 border-l-red-500' : task.priority === 'medium' ? 'border-l-4 border-l-yellow-500' : 'border-l-4 border-l-green-500'}`}
              >
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <h3 className={`font-medium ${task.status === 'completed' ? 'text-gray-400 line-through' : 'text-gray-900'}`}>{task.title}</h3>
                  <div className="flex items-center space-x-4 mt-2">
                    <span className="inline-flex items-center px-2 py-1 rounded text-xs font-medium bg-red-100 text-red-700">
                      {task.priority.charAt(0).toUpperCase() + task.priority.slice(1)}
                    </span>
                    <span className="text-sm text-gray-500 flex items-center">
                      <Calendar className="w-3 h-3 mr-1" />
                      {new Date(task.dueDate).toLocaleDateString()}
                    </span>
                  </div>
                </div>
                <div className="flex items-center space-x-2">
                  <button className="p-2 hover:bg-gray-100 rounded">
                    <Filter className="w-4 h-4 text-gray-500" />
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

export default Tasks