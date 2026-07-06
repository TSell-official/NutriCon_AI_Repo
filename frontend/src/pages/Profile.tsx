import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { UserCircle, Save, Loader2, CheckCircle } from 'lucide-react';
import { api } from '../services/api';

interface Props {
  userId: string;
  userName: string;
  setUserName: (name: string) => void;
}

export default function Profile({ userId, userName, setUserName }: Props) {
  const [form, setForm] = useState({
    age: '',
    gender: '',
    height: '',
    weight: '',
    goal_weight: '',
    activity_level: 'moderate',
    diet_type: 'general',
    budget: '',
    health_goals: '',
    food_allergies: '',
    medical_dietary_restrictions: '',
    target_calories: '',
    target_protein: '',
  });
  
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(false); // Can be used to show loading state if fetch was implemented

  const handleSave = async () => {
    setSaving(true);
    try {
      await api.updateProfile({
        user_id: userId,
        age: form.age ? parseInt(form.age) : undefined,
        gender: form.gender || undefined,
        height: form.height ? parseFloat(form.height) : undefined,
        weight: form.weight ? parseFloat(form.weight) : undefined,
        goal_weight: form.goal_weight ? parseFloat(form.goal_weight) : undefined,
        activity_level: form.activity_level,
        diet_type: form.diet_type,
        budget: form.budget ? parseFloat(form.budget) : undefined,
        health_goals: form.health_goals ? form.health_goals.split(',').map(s => s.trim()).filter(Boolean) : undefined,
        food_allergies: form.food_allergies ? form.food_allergies.split(',').map(s => s.trim()).filter(Boolean) : undefined,
        medical_dietary_restrictions: form.medical_dietary_restrictions ? form.medical_dietary_restrictions.split(',').map(s => s.trim()).filter(Boolean) : undefined,
        target_calories: form.target_calories ? parseInt(form.target_calories) : undefined,
        target_protein: form.target_protein ? parseInt(form.target_protein) : undefined,
      });
      setSaved(true);
      setTimeout(() => setSaved(false), 3000);
    } catch (err) {
      console.error(err);
    } finally {
      setSaving(false);
    }
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      <div>
        <h1 className="text-3xl font-bold gradient-text">Nutrition Profile</h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">Personalize your concierge targets</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="glass-card p-6 flex flex-col items-center col-span-1 h-fit"
        >
          <div className="w-32 h-32 rounded-2xl bg-gradient-to-br from-amber-500 to-orange-400 flex items-center justify-center shadow-2xl shadow-orange-500/30 mb-4">
            <UserCircle className="w-16 h-16 text-white" />
          </div>
          <h2 className="text-2xl font-bold text-center">{userName}</h2>
          <p className="text-sm text-slate-400 text-center mt-1">Premium Member</p>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.1 }}
          className="glass-card p-8 space-y-6 col-span-1 md:col-span-2"
        >
          <div>
            <h3 className="text-xl font-bold mb-4 border-b border-slate-200 dark:border-white/5 pb-2">Biometrics</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Age</label>
                <input type="number" placeholder="25" value={form.age} onChange={e => setForm({ ...form, age: e.target.value })} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Gender</label>
                <select value={form.gender} onChange={e => setForm({ ...form, gender: e.target.value })} className="input-field">
                  <option value="">Select...</option>
                  <option value="male">Male</option>
                  <option value="female">Female</option>
                  <option value="other">Other</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Height (cm)</label>
                <input type="number" placeholder="175" value={form.height} onChange={e => setForm({ ...form, height: e.target.value })} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Current Weight (kg)</label>
                <input type="number" placeholder="70" value={form.weight} onChange={e => setForm({ ...form, weight: e.target.value })} className="input-field" />
              </div>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-bold mb-4 border-b border-slate-200 dark:border-white/5 pb-2">Goals & Preferences</h3>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Goal Weight (kg)</label>
                <input type="number" placeholder="65" value={form.goal_weight} onChange={e => setForm({ ...form, goal_weight: e.target.value })} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Weekly Grocery Budget ($)</label>
                <input type="number" placeholder="150" value={form.budget} onChange={e => setForm({ ...form, budget: e.target.value })} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Activity Level</label>
                <select value={form.activity_level} onChange={e => setForm({ ...form, activity_level: e.target.value })} className="input-field">
                  <option value="sedentary">Sedentary (Office job)</option>
                  <option value="light">Light (1-3 days/wk)</option>
                  <option value="moderate">Moderate (3-5 days/wk)</option>
                  <option value="active">Active (6-7 days/wk)</option>
                  <option value="very_active">Very Active (Physical job)</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Diet Type</label>
                <select value={form.diet_type} onChange={e => setForm({ ...form, diet_type: e.target.value })} className="input-field">
                  <option value="general">General Balanced</option>
                  <option value="keto">Keto</option>
                  <option value="paleo">Paleo</option>
                  <option value="vegan">Vegan</option>
                  <option value="vegetarian">Vegetarian</option>
                  <option value="mediterranean">Mediterranean</option>
                </select>
              </div>
              <div className="sm:col-span-2">
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Food Allergies (comma separated)</label>
                <input type="text" placeholder="Peanuts, Shellfish" value={form.food_allergies} onChange={e => setForm({ ...form, food_allergies: e.target.value })} className="input-field" />
              </div>
            </div>
          </div>

          <div>
            <h3 className="text-xl font-bold mb-4 border-b border-slate-200 dark:border-white/5 pb-2">Manual Overrides</h3>
            <p className="text-sm text-slate-400 mb-4">The AI will calculate these automatically, but you can override them here.</p>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Target Calories</label>
                <input type="number" placeholder="2000" value={form.target_calories} onChange={e => setForm({ ...form, target_calories: e.target.value })} className="input-field" />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-500 mb-1.5">Target Protein (g)</label>
                <input type="number" placeholder="150" value={form.target_protein} onChange={e => setForm({ ...form, target_protein: e.target.value })} className="input-field" />
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3 pt-6 border-t border-slate-200 dark:border-white/5">
            <button
              onClick={handleSave}
              disabled={saving}
              className="btn-primary flex items-center gap-2 disabled:opacity-50 px-8 py-3"
            >
              {saving ? <Loader2 className="w-5 h-5 animate-spin" /> : <Save className="w-5 h-5" />}
              {saving ? 'Saving...' : 'Save Profile'}
            </button>
            {saved && (
              <motion.span
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                className="flex items-center gap-2 text-emerald-500 font-bold bg-emerald-500/10 px-4 py-2 rounded-lg"
              >
                <CheckCircle className="w-5 h-5" /> Successfully Saved
              </motion.span>
            )}
          </div>
        </motion.div>
      </div>
    </div>
  );
}
