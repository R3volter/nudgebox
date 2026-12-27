import { useState } from 'react'
import { ChevronLeft, ChevronRight, Plus, Mail, FolderOpen, CheckSquare, Clock } from 'lucide-react'

const Calendar = () => {
  const [currentMonth, setCurrentMonth] = useState(new Date(2024, 11, 1)) // December 2024
  
  // Sample calendar events
  const events = [
    { id: 1, title: 'Team Standup', date: '2024-12-27', start: '10:00', end: '10:30', color: 'bg-blue-500' },
    { id: 2, title: 'Client Review Meeting', date: '2024-12-28', start: '14:00', end: '15:30', color: 'bg-purple-500' },
    { id: 3, title: 'Project Deadline', date: '2024-12-30', start: 'All day', color: 'bg-red-500' },
  ]

  // Generate calendar days for current month
  const year = currentMonth.getFullYear()
  const month = currentMonth.getMonth()
  const firstDay = new Date(year, month, 1)
  const daysInMonth = new Date(year, month + 1, 0).getDate()
  const startingDay = firstDay.getDay()
  
  const calendarDays = Array(startingDay).fill(null)
  for (let day = 1; day <= daysInMonth; day++) {
    calendarDays.push(day)
  }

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
            <h2 className="text-2xl font-bold text-gray-900">Calendar</h2>
            <p className="text-gray-500 mt-1">{new Date(year, month).toLocaleString('default', { month: 'long', year: 'numeric' })}</p>
          </div>
          <div className="flex items-center space-x-4">
            <button className="p-2 hover:bg-gray-200 rounded-lg" onClick={() => setCurrentMonth(new Date(year, month - 1, 1))}>
              <ChevronLeft className="w-5 h-5 text-gray-600" />
            </button>
            <button className="flex items-center space-x-2 px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
              <Plus className="w-4 h-4" />
              <span>Add Event</span>
            </button>
            <button className="p-2 hover:bg-gray-200 rounded-lg" onClick={() => setCurrentMonth(new Date(year, month + 1, 1))}>
              <ChevronRight className="w-5 h-5 text-gray-600" />
            </button>
          </div>
        </header>

        {/* Calendar Grid */}
        <div className="bg-white rounded-lg shadow-sm border overflow-hidden">
          <div className="grid grid-cols-7 bg-gray-50 border-b">
            {['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'].map((day) => (
              <div key={day} className="px-4 py-3 text-center text-sm font-medium text-gray-700">
                {day}
              </div>
            ))}
          </div>
          <div className="grid grid-cols-7 bg-white divide-y divide-gray-100">
            {calendarDays.map((day, index) => {
              const dateStr = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`
              const dayEvents = events.filter(e => e.date === dateStr)

              return (
                <div key={index} className="min-h-32 p-2 hover:bg-gray-50 transition-colors">
                  {day && (
                    <>
                      <div className="text-right text-sm font-medium text-gray-700 mb-2">{day}</div>
                      {dayEvents.map(event => (
                        <div key={event.id} className={`text-xs p-1 rounded mb-1 ${event.color} text-white cursor-pointer hover:opacity-90`}>
                          {event.title}
                        </div>
                      ))}
                    </>
                  )}
                </div>
              )
            })}
          </div>
        </div>
      </main>
    </div>
  )
}

export default Calendar