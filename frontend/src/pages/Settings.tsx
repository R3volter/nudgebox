import { Bell, Lock, User, Download, Trash2, Mail, FolderOpen, CheckSquare, Clock } from 'lucide-react'

const Settings = () => {
  const notificationOptions = [
    { id: 'email', label: 'Email Notifications' },
    { id: 'push', label: 'Push Notifications' },
    { id: 'sms', label: 'SMS Alerts' },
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
        <header className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900">Settings</h2>
          <p className="text-gray-500 mt-1">Manage your preferences and account settings</p>
        </header>

        {/* Profile Section */}
        <section className="mb-8">
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <User className="w-5 h-5 mr-2" />
              Profile Settings
            </h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
                <input type="text" defaultValue="John Doe" className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input type="email" defaultValue="john@example.com" className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Bio</label>
                <textarea rows={3} defaultValue="Software engineer and open-source enthusiast." className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent" />
              </div>
              <button className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
                Save Changes
              </button>
            </div>
          </div>
        </section>

        {/* Notifications Section */}
        <section className="mb-8">
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <Bell className="w-5 h-5 mr-2" />
              Notification Preferences
            </h3>
            <div className="space-y-4">
              {notificationOptions.map((option) => (
                <div key={option.id} className="flex items-center justify-between py-2 border-b">
                  <span className="text-gray-700">{option.label}</span>
                  <label className="relative inline-flex items-center cursor-pointer">
                    <input type="checkbox" defaultChecked={option.id === 'email'} className="sr-only peer" />
                    <div className="w-11 h-6 bg-gray-200 peer-focus:outline-none peer-focus:ring-4 peer-focus:ring-blue-300 rounded-full peer peer-checked:after:translate-x-full peer-checked:after:border-white after:content-[''] after:absolute after:top-[2px] after:left-[2px] after:bg-white after:border-gray-300 after:border after:rounded-full after:h-5 after:w-5 after:transition-all peer-checked:bg-blue-600"></div>
                  </label>
                </div>
              ))}
            </div>
          </div>
        </section>

        {/* Security Section */}
        <section className="mb-8">
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center">
              <Lock className="w-5 h-5 mr-2" />
              Security Settings
            </h3>
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Current Password</label>
                <input type="password" placeholder="Enter current password" className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent" />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">New Password</label>
                <input type="password" placeholder="Enter new password" className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent" />
              </div>
              <button className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors">
                Update Password
              </button>
            </div>
          </div>
        </section>

        {/* Data Management Section */}
        <section className="mb-8">
          <div className="bg-white rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center justify-between">
              <span>Data Management</span>
              <span className="text-sm font-normal text-gray-500">Manage your downloaded files and backups</span>
            </h3>
            <div className="flex space-x-4">
              <button className="flex items-center px-4 py-2 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition-colors">
                <Download className="w-4 h-4 mr-2" />
                Download All Data
              </button>
              <button className="flex items-center px-4 py-2 bg-red-50 text-red-600 rounded-lg hover:bg-red-100 transition-colors">
                <Trash2 className="w-4 h-4 mr-2" />
                Clear Cache
              </button>
            </div>
          </div>
        </section>

        {/* About Section */}
        <section>
          <div className="bg-blue-50 rounded-lg shadow-sm border p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-2">About Nudgebox</h3>
            <p className="text-gray-600 mb-4">Version 1.0.0 - A personal productivity and task management tool</p>
            <div className="grid grid-cols-2 gap-4 text-sm text-gray-600">
              <div><span className="font-medium">License:</span> MIT</div>
              <div><span className="font-medium">Database:</span> SQLite</div>
              <div><span className="font-medium">Backend:</span> FastAPI</div>
              <div><span className="font-medium">Frontend:</span> React + Vite</div>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}

export default Settings