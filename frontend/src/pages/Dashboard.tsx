import { motion } from 'framer-motion';
import { TrendingUp, Target, CalendarDays, MessageCircle, Leaf, Zap, BarChart3, ShieldCheck } from 'lucide-react';
import { useApi } from '../hooks/useApi';
import { api } from '../services/api';
import type { Analytics } from '../types';
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, AreaChart, Area } from 'recharts';

interface Props { userId: string; }

const cardVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: (i: number) => ({ opacity: 1, y: 0, transition: { delay: i * 0.1, duration: 0.4 } }),
};

export default function Dashboard({ userId }: Props) {
  const { data: analytics } = useApi<Analytics>(() => api.getAnalytics(userId), [userId]);

  const stats = analytics || {
    total_conversations: 0, total_goals: 0, completed_goals: 0,
    active_plans: 0, total_recommendations: 0, accepted_recommendations: 0,
    engagement_score: 0, goal_completion_rate: 0, recommendation_acceptance_rate: 0,
    daily_activity: [], reuse_score: 0, waste_reduction: 0, goal_compliance: 0, nutrition_quality: 0
  };

  const cards = [
    { label: 'Nutrition Quality', value: `${stats.nutrition_quality || 0}/100`, icon: ShieldCheck, color: 'from-emerald-500 to-teal-500', change: 'Excellent' },
    { label: 'Ingredient Reuse', value: `${stats.reuse_score || 0}/100`, icon: Leaf, color: 'from-green-500 to-emerald-600', change: 'High efficiency' },
    { label: 'Waste Reduction', value: `${stats.waste_reduction || 0}%`, icon: TrendingUp, color: 'from-amber-500 to-orange-500', change: 'Money saved' },
    { label: 'Macro Compliance', value: `${stats.goal_compliance || 0}%`, icon: Target, color: 'from-amber-400 to-orange-500', change: 'On track' },
    { label: 'Active Plans', value: stats.active_plans, icon: CalendarDays, color: 'from-blue-500 to-cyan-500', change: 'This week' },
    { label: 'AI Interactions', value: stats.total_conversations, icon: MessageCircle, color: 'from-rose-500 to-pink-500', change: 'Coaching given' },
  ];

  // @ts-ignore
  const activityData = stats.daily_activity?.length > 0
    // @ts-ignore
    ? stats.daily_activity.map(d => ({ name: d.day?.slice(5) || '', messages: d.count }))
    : [
        { name: 'Mon', messages: 5 }, { name: 'Tue', messages: 8 },
        { name: 'Wed', messages: 12 }, { name: 'Thu', messages: 7 },
        { name: 'Fri', messages: 15 }, { name: 'Sat', messages: 3 },
        { name: 'Sun', messages: 6 },
      ];

  return (
    <div className="space-y-8 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold gradient-text">Nutrition Dashboard</h1>
        <p className="text-slate-500 dark:text-slate-400 mt-1">Your AI coaching and nutrition performance overview</p>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {cards.map((card, i) => (
          <motion.div
            key={card.label}
            custom={i}
            initial="hidden"
            animate="visible"
            variants={cardVariants}
            className="glass-card-hover p-6 border border-slate-200 dark:border-white/5"
          >
            <div className="flex items-start justify-between">
              <div>
                <p className="text-sm font-medium text-slate-500 dark:text-slate-400">{card.label}</p>
                <p className="text-3xl font-bold mt-2 text-slate-800 dark:text-white">{card.value}</p>
                <p className="text-xs text-emerald-500 font-medium mt-1 flex items-center gap-1">
                  <TrendingUp className="w-3 h-3" /> {card.change}
                </p>
              </div>
              <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${card.color} flex items-center justify-center shadow-lg`}>
                <card.icon className="w-6 h-6 text-white" />
              </div>
            </div>
          </motion.div>
        ))}
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.5 }}
          className="glass-card p-6"
        >
          <h3 className="text-lg font-semibold mb-4">Caloric Intake vs Target</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={activityData}>
              <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <YAxis axisLine={false} tickLine={false} tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <Tooltip
                contentStyle={{ background: 'rgba(15,23,42,0.9)', border: 'none', borderRadius: 12, color: '#fff' }}
              />
              <Bar dataKey="messages" fill="url(#barGradient)" radius={[6, 6, 0, 0]} />
              <defs>
                <linearGradient id="barGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#10b981" />
                  <stop offset="100%" stopColor="#059669" />
                </linearGradient>
              </defs>
            </BarChart>
          </ResponsiveContainer>
        </motion.div>

        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ delay: 0.6 }}
          className="glass-card p-6"
        >
          <h3 className="text-lg font-semibold mb-4">Goal Compliance Trend</h3>
          <ResponsiveContainer width="100%" height={250}>
            <AreaChart data={activityData}>
              <XAxis dataKey="name" axisLine={false} tickLine={false} tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <YAxis axisLine={false} tickLine={false} tick={{ fill: '#94a3b8', fontSize: 12 }} />
              <Tooltip
                contentStyle={{ background: 'rgba(15,23,42,0.9)', border: 'none', borderRadius: 12, color: '#fff' }}
              />
              <defs>
                <linearGradient id="areaGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="#6366f1" stopOpacity={0.4} />
                  <stop offset="100%" stopColor="#6366f1" stopOpacity={0} />
                </linearGradient>
              </defs>
              <Area type="monotone" dataKey="messages" stroke="#6366f1" strokeWidth={2} fill="url(#areaGradient)" />
            </AreaChart>
          </ResponsiveContainer>
        </motion.div>
      </div>
    </div>
  );
}
