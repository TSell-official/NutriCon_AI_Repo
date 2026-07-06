import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { useState, useEffect } from 'react';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import Chat from './pages/Chat';
import Goals from './pages/Goals';
import Plans from './pages/Plans';
import Pantry from './pages/Pantry';
import Profile from './pages/Profile';
import { api } from './services/api';

export default function App() {
  const [userId, setUserId] = useState<string>(() => localStorage.getItem('nutricon_user_id') || '');
  const [userName, setUserName] = useState<string>(() => localStorage.getItem('nutricon_user_name') || '');
  const [darkMode, setDarkMode] = useState(true);

  useEffect(() => {
    document.documentElement.classList.toggle('dark', darkMode);
  }, [darkMode]);

  // Request notification permission
  useEffect(() => {
    if ('Notification' in window && Notification.permission === 'default') {
      // Small delay to not overwhelm the user immediately on first load
      const timer = setTimeout(() => {
        Notification.requestPermission();
      }, 3000);
      return () => clearTimeout(timer);
    }
  }, []);

  // Auto-create user on first visit
  useEffect(() => {
    if (!userId) {
      api.createUser('User', `user_${Date.now()}@nutricon.ai`)
        .then((user) => {
          const id = user.id;
          const name = user.name;
          setUserId(id);
          setUserName(name);
          localStorage.setItem('nutricon_user_id', id);
          localStorage.setItem('nutricon_user_name', name);
        })
        .catch(console.error);
    }
  }, [userId]);

  if (!userId) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#050505]">
        <div className="animate-pulse-slow">
          <div className="text-3xl font-bold gradient-text">NutriCon AI</div>
          <p className="text-slate-400 mt-2 text-center">Initializing...</p>
        </div>
      </div>
    );
  }

  return (
    <BrowserRouter>
      <Layout userName={userName} darkMode={darkMode} setDarkMode={setDarkMode}>
        <Routes>
          <Route path="/" element={<Chat userId={userId} />} />
          <Route path="/analytics" element={<Dashboard userId={userId} />} />
          <Route path="/goals" element={<Goals userId={userId} />} />
          <Route path="/plans" element={<Plans userId={userId} />} />
          <Route path="/pantry" element={<Pantry userId={userId} />} />
          <Route path="/profile" element={<Profile userId={userId} userName={userName} setUserName={setUserName} />} />
        </Routes>
      </Layout>
    </BrowserRouter>
  );
}
