import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, Link, useLocation } from 'react-router-dom';
import { AuthProvider, useAuth } from './context/AuthContext';
import { PageLoader } from './components/common/Loader';
import { FiHome, FiClock, FiUser, FiLogOut, FiCpu } from 'react-icons/fi';

// Pages (to be written next)
import Login from './pages/Login';
import Register from './pages/Register';
import Dashboard from './pages/Dashboard';
import History from './pages/History';
import Profile from './pages/Profile';
import ForgotPassword from './pages/ForgotPassword';

// Protected Route Guard
const ProtectedRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) return <PageLoader />;
  return isAuthenticated ? children : <Navigate to="/login" replace />;
};

// Guest Route Guard (Redirects away from Login/Register if logged in)
const GuestRoute = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();
  if (loading) return <PageLoader />;
  return !isAuthenticated ? children : <Navigate to="/" replace />;
};

// Main Layout component containing Navbar/Sidebar
const DashboardLayout = ({ children }) => {
  const { user, logout } = useAuth();
  const location = useLocation();

  const navLinks = [
    { name: 'Dashboard', path: '/', icon: FiHome },
    { name: 'Scan History', path: '/history', icon: FiClock },
    { name: 'Profile Settings', path: '/profile', icon: FiUser },
  ];

  return (
    <div className="flex min-h-screen bg-dark-950 text-slate-100">
      {/* Glassmorphic Sidebar */}
      <aside className="w-64 border-r border-slate-800 bg-slate-900/40 backdrop-blur-md hidden md:flex flex-col justify-between p-6">
        <div className="flex flex-col gap-8">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-brand-600 flex items-center justify-center glow-border-green shadow-lg shadow-brand-500/10">
              <FiCpu className="text-xl text-white animate-pulse" />
            </div>
            <div>
              <h2 className="font-semibold text-base tracking-wide glow-text-green text-brand-400">AgriVision AI</h2>
              <p className="text-[10px] text-slate-500 font-semibold tracking-widest uppercase">Intel System</p>
            </div>
          </div>
          
          <nav className="flex flex-col gap-1.5">
            {navLinks.map((link) => {
              const Icon = link.icon;
              const isActive = location.pathname === link.path;
              return (
                <Link
                  key={link.path}
                  to={link.path}
                  className={`
                    flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium transition-all duration-200
                    ${isActive 
                      ? 'bg-brand-600/15 text-brand-400 border border-brand-500/20 shadow-inner' 
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/40 border border-transparent'
                    }
                  `}
                >
                  <Icon className="text-lg" />
                  {link.name}
                </Link>
              );
            })}
          </nav>
        </div>

        <div className="flex flex-col gap-4">
          <div className="p-4 rounded-xl bg-slate-800/20 border border-slate-800 flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-slate-700/50 flex items-center justify-center font-bold text-brand-400">
              {user?.name?.charAt(0).toUpperCase()}
            </div>
            <div className="truncate">
              <h4 className="text-xs font-semibold text-slate-200 truncate">{user?.name}</h4>
              <p className="text-[10px] text-slate-500 truncate">{user?.email}</p>
            </div>
          </div>
          <button
            onClick={logout}
            className="flex items-center gap-3 px-4 py-3 rounded-xl text-sm font-medium text-rose-400 hover:text-rose-300 hover:bg-rose-500/5 border border-transparent hover:border-rose-500/10 transition-all duration-200"
          >
            <FiLogOut className="text-lg" />
            Sign Out
          </button>
        </div>
      </aside>

      {/* Main Content Pane */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Mobile Header */}
        <header className="h-16 border-b border-slate-800 bg-slate-900/30 backdrop-blur-md px-6 flex md:hidden items-center justify-between">
          <div className="flex items-center gap-2">
            <FiCpu className="text-brand-500 text-xl" />
            <h2 className="font-semibold text-slate-100">AgriVision AI</h2>
          </div>
          <div className="flex items-center gap-4">
            <Link to="/profile" className="w-8 h-8 rounded-lg bg-brand-600/20 text-brand-400 flex items-center justify-center font-bold">
              {user?.name?.charAt(0).toUpperCase()}
            </Link>
            <button onClick={logout} className="text-rose-400">
              <FiLogOut className="text-lg" />
            </button>
          </div>
        </header>

        {/* Dynamic View Scroll Container */}
        <main className="flex-1 overflow-y-auto p-4 md:p-8">
          {children}
        </main>
      </div>
    </div>
  );
};

const App = () => {
  return (
    <Router>
      <AuthProvider>
        <Routes>
          {/* Guest routes */}
          <Route path="/login" element={<GuestRoute><Login /></GuestRoute>} />
          <Route path="/register" element={<GuestRoute><Register /></GuestRoute>} />
          <Route path="/forgot-password" element={<GuestRoute><ForgotPassword /></GuestRoute>} />

          {/* Protected routes wrapped in Layout */}
          <Route path="/" element={<ProtectedRoute><DashboardLayout><Dashboard /></DashboardLayout></ProtectedRoute>} />
          <Route path="/history" element={<ProtectedRoute><DashboardLayout><History /></DashboardLayout></ProtectedRoute>} />
          <Route path="/profile" element={<ProtectedRoute><DashboardLayout><Profile /></DashboardLayout></ProtectedRoute>} />

          {/* Redirect anything else to Dashboard */}
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </AuthProvider>
    </Router>
  );
};

export default App;
