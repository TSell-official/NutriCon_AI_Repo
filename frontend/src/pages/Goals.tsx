import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Target, Plus, CheckCircle2, Clock, TrendingUp, X } from 'lucide-react';
import { useApi } from '../hooks/useApi';
import { api } from '../services/api';
import type { Goal } from '../types';

interface Props { userId: string; }

export default function Goals({ userId }: Props) {
  const { data: goals, refetch } = useApi<Goal[]>(() => api.getGoals(userId), [userId]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ title: '', description: '', category: 'health', target_value: '', unit: '', priority: 1 });
  const [loading, setLoading] = useState(false);

  const handleCreate = async () => {
    if (!form.title.trim()) return;
    setLoading(true);
    try {
      await api.createGoal({
        user_id: userId,
        title: form.title,
        description: form.description,
        category: form.category,
        target_value: form.target_value ? parseFloat(form.target_value) : undefined,
        unit: form.unit,
        priority: form.priority,
      });
      setForm({ title: '', description: '', category: 'health', target_value: '', unit: '', priority: 1 });
      setShowForm(false);
      refetch();
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleComplete = async (goalId: string) => {
    await api.updateGoal(goalId, { status: 'completed' });
    refetch();
  };

  const categories: Record<string, string> = {
    health: 'from-emerald-500 to-teal-500',
    fitness: 'from-orange-500 to-amber-500',
    nutrition: 'from-green-500 to-lime-500',
    productivity: 'from-blue-500 to-cyan-500',
    finance: 'from-yellow-500 to-orange-500',
    general: 'from-amber-400 to-orange-500',
    learning: 'from-purple-500 to-pink-500',
  };

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold">Goals</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Track and achieve your personal goals</p>
        </div>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary flex items-center gap-2">
          {showForm ? <X className="w-4 h-4" /> : <Plus className="w-4 h-4" />}
          {showForm ? 'Cancel' : 'New Goal'}
        </button>
      </div>

      {/* Create Goal Form */}
      <AnimatePresence>
        {showForm && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            className="glass-card p-6 space-y-4"
          >
            <h3 className="text-lg font-semibold">Create a New Goal</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <input
                type="text" placeholder="Goal title..." value={form.title}
                onChange={e => setForm({ ...form, title: e.target.value })}
                className="input-field"
              />
              <select
                value={form.category}
                onChange={e => setForm({ ...form, category: e.target.value })}
                className="input-field"
              >
                {Object.keys(categories).map(c => (
                  <option key={c} value={c}>{c.charAt(0).toUpperCase() + c.slice(1)}</option>
                ))}
              </select>
              <input
                type="text" placeholder="Description..." value={form.description}
                onChange={e => setForm({ ...form, description: e.target.value })}
                className="input-field md:col-span-2"
              />
              <input
                type="number" placeholder="Target value" value={form.target_value}
                onChange={e => setForm({ ...form, target_value: e.target.value })}
                className="input-field"
              />
              <input
                type="text" placeholder="Unit (e.g. kg, miles, hours)" value={form.unit}
                onChange={e => setForm({ ...form, unit: e.target.value })}
                className="input-field"
              />
            </div>
            <button onClick={handleCreate} disabled={loading || !form.title} className="btn-primary disabled:opacity-50">
              {loading ? 'Creating...' : 'Create Goal'}
            </button>
          </motion.div>
        )}
      </AnimatePresence>

      {/* Goals Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {(!goals || goals.length === 0) && !showForm && (
          <div className="md:col-span-2 glass-card p-12 text-center">
            <Target className="w-12 h-12 text-slate-300 dark:text-slate-600 mx-auto mb-4" />
            <h3 className="text-lg font-semibold mb-2">No goals yet</h3>
            <p className="text-slate-400 mb-4">Set your first goal to get started with your AI concierge.</p>
            <button onClick={() => setShowForm(true)} className="btn-primary">Create Your First Goal</button>
          </div>
        )}
        {goals?.map((goal, i) => (
          <motion.div
            key={goal.id}
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className="glass-card-hover p-6 space-y-4"
          >
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${categories[goal.category] || categories.general} flex items-center justify-center`}>
                  <Target className="w-5 h-5 text-white" />
                </div>
                <div>
                  <h3 className="font-semibold">{goal.title}</h3>
                  <p className="text-xs text-slate-400 capitalize">{goal.category}</p>
                </div>
              </div>
              {goal.status === 'active' ? (
                <button onClick={() => handleComplete(goal.id)} className="text-emerald-500 hover:text-emerald-400 transition-colors">
                  <CheckCircle2 className="w-5 h-5" />
                </button>
              ) : (
                <span className="text-xs font-medium px-2 py-1 rounded-full bg-emerald-500/10 text-emerald-500">Done</span>
              )}
            </div>
            {goal.description && <p className="text-sm text-slate-500 dark:text-slate-400">{goal.description}</p>}

            {goal.target_value !== null && goal.target_value !== undefined && (
              <div>
                <div className="flex items-center justify-between text-sm mb-2">
                  <span className="text-slate-400">Progress</span>
                  <span className="font-medium">{goal.current_value} / {goal.target_value} {goal.unit}</span>
                </div>
                <div className="w-full h-2 rounded-full bg-slate-100 dark:bg-white/5 overflow-hidden">
                  <motion.div
                    initial={{ width: 0 }}
                    animate={{ width: `${Math.min(goal.progress, 100)}%` }}
                    transition={{ duration: 0.8, ease: 'easeOut' }}
                    className={`h-full rounded-full bg-gradient-to-r ${categories[goal.category] || categories.general}`}
                  />
                </div>
              </div>
            )}

            <div className="flex items-center gap-4 text-xs text-slate-400">
              <span className="flex items-center gap-1"><TrendingUp className="w-3 h-3" /> Priority {goal.priority}</span>
              {goal.deadline && <span className="flex items-center gap-1"><Clock className="w-3 h-3" /> {goal.deadline}</span>}
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
}
