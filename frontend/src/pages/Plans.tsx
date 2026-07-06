import { useState } from 'react';
import { motion } from 'framer-motion';
import { CalendarDays, Plus, Loader2, ListOrdered, ShoppingCart } from 'lucide-react';
import { useApi } from '../hooks/useApi';
import { api } from '../services/api';
import type { Plan, ShoppingList } from '../types';

interface Props { userId: string; }

export default function Plans({ userId }: Props) {
  const { data: plans, refetch } = useApi<Plan[]>(() => api.getPlans(userId), [userId]);
  const { data: shoppingList, refetch: refetchShopping } = useApi<ShoppingList>(() => api.getShoppingList(userId), [userId]);
  
  const [generating, setGenerating] = useState(false);
  const [activeTab, setActiveTab] = useState<'meals' | 'shopping'>('meals');

  const handleGenerate = async () => {
    setGenerating(true);
    try {
      await api.generatePlan({ user_id: userId, plan_type: 'weekly' });
      refetch();
      refetchShopping();
      setActiveTab('meals');
    } catch (err) {
      console.error(err);
    } finally {
      setGenerating(false);
    }
  };

  const activePlan = plans?.[0]; // Show the latest plan

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">Meal Plans</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">7-Day Optimized Nutrition & Shopping</p>
        </div>
        <button
          onClick={handleGenerate}
          disabled={generating}
          className="btn-primary flex items-center gap-2 disabled:opacity-50"
        >
          {generating ? <Loader2 className="w-4 h-4 animate-spin" /> : <Plus className="w-4 h-4" />}
          Generate 7-Day Plan
        </button>
      </div>

      {!activePlan ? (
        <div className="glass-card p-12 text-center">
          <CalendarDays className="w-12 h-12 text-slate-300 dark:text-slate-600 mx-auto mb-4" />
          <h3 className="text-lg font-semibold mb-2">No plans yet</h3>
          <p className="text-slate-400 mb-4">Generate your first AI-optimized 7-day meal plan.</p>
          <button onClick={handleGenerate} disabled={generating} className="btn-primary">Generate Now</button>
        </div>
      ) : (
        <div className="glass-card overflow-hidden">
          
          <div className="flex border-b border-slate-200 dark:border-white/5">
            <button 
              className={`flex-1 py-4 text-center font-medium transition-colors ${activeTab === 'meals' ? 'text-orange-500 border-b-2 border-orange-500' : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'}`}
              onClick={() => setActiveTab('meals')}
            >
              <ListOrdered className="w-5 h-5 inline-block mr-2" /> Meal Plan
            </button>
            <button 
              className={`flex-1 py-4 text-center font-medium transition-colors ${activeTab === 'shopping' ? 'text-orange-500 border-b-2 border-orange-500' : 'text-slate-500 hover:text-slate-700 dark:hover:text-slate-300'}`}
              onClick={() => setActiveTab('shopping')}
            >
              <ShoppingCart className="w-5 h-5 inline-block mr-2" /> Shopping List
            </button>
          </div>

          <div className="p-6 bg-slate-50/50 dark:bg-slate-900/50">
            {/* Header info */}
            <div className="flex items-center justify-between mb-6">
              <div>
                <h3 className="text-xl font-bold">{activePlan.title}</h3>
                <p className="text-slate-500">{activePlan.description}</p>
              </div>
              <div className="text-right">
                <div className="text-sm font-semibold text-emerald-500">Reuse Score: {activePlan.reuse_score?.toFixed(0) || 0}/100</div>
                <div className="text-sm font-semibold text-emerald-500">Waste Reduction: {activePlan.waste_score?.toFixed(0) || 0}/100</div>
                <div className="text-sm font-semibold text-orange-500">Est. Cost: ${activePlan.estimated_cost?.toFixed(2) || '0.00'}</div>
              </div>
            </div>

            {activeTab === 'meals' && (
              <div className="space-y-6">
                {activePlan.weekly_plan?.map(day => (
                  <div key={day.day} className="bg-white dark:bg-slate-800 rounded-xl p-4 shadow-sm border border-slate-200 dark:border-white/5">
                    <h4 className="font-bold mb-4 text-lg border-b border-slate-100 dark:border-white/5 pb-2">Day {day.day}</h4>
                    <div className="space-y-3">
                      {day.items?.map(item => (
                        <div key={item.id} className="flex flex-col md:flex-row md:items-center justify-between p-3 bg-slate-50 dark:bg-slate-900/50 rounded-lg">
                          <div>
                            <span className="text-xs font-bold text-orange-500 uppercase tracking-wide">{item.time_slot}</span>
                            <h5 className="font-semibold text-md">{item.title}</h5>
                          </div>
                          <div className="flex gap-4 mt-2 md:mt-0 text-sm font-medium text-slate-500">
                            <span className="text-amber-500">{item.recipe?.calories} kcal</span>
                            <span className="text-blue-500">{item.recipe?.protein}g P</span>
                            <span className="text-emerald-500">{item.recipe?.carbs}g C</span>
                            <span className="text-rose-500">{item.recipe?.fat}g F</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}

            {activeTab === 'shopping' && shoppingList && (
              <div className="space-y-6">
                <div className="bg-orange-50 dark:bg-orange-900/20 text-orange-700 dark:text-orange-300 p-4 rounded-xl font-medium flex justify-between">
                  <span>Estimated Total Cost</span>
                  <span>${shoppingList.estimated_total_cost?.toFixed(2) || '0.00'}</span>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {Object.entries(shoppingList.categories || {}).map(([category, items]) => (
                    <div key={category} className="bg-white dark:bg-slate-800 rounded-xl p-4 shadow-sm border border-slate-200 dark:border-white/5">
                      <h4 className="font-bold mb-3 text-lg border-b border-slate-100 dark:border-white/5 pb-2">{category}</h4>
                      <ul className="space-y-2">
                        {items.map((item, idx) => (
                          <li key={idx} className="flex justify-between items-center text-sm">
                            <span>{item.name}</span>
                            <span className="text-slate-500 font-medium">{item.quantity} {item.unit}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
