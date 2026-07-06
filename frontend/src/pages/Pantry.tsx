import { useState } from 'react';
import { api } from '../services/api';
import { useApi } from '../hooks/useApi';
import type { PantryItem } from '../types';

interface Props { userId: string; }

export default function Pantry({ userId }: Props) {
  const { data: pantryItems, refetch } = useApi<PantryItem[]>(() => api.getPantry(userId), [userId]);
  const [showForm, setShowForm] = useState(false);
  const [form, setForm] = useState({ name: '', quantity: '', unit: '', category: 'Produce' });

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    await api.addPantryItem(userId, {
      ...form,
      quantity: parseFloat(form.quantity) || 1
    });
    setShowForm(false);
    setForm({ name: '', quantity: '', unit: '', category: 'Produce' });
    refetch();
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-3xl font-bold gradient-text">My Pantry</h1>
          <p className="text-slate-500 dark:text-slate-400 mt-1">Manage your ingredients to reduce waste and save money.</p>
        </div>
        <button onClick={() => setShowForm(true)} className="btn-primary">
          + Add Item
        </button>
      </div>

      {showForm && (
        <form onSubmit={handleAdd} className="glass-card p-6 space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <input type="text" placeholder="Item Name (e.g., Chicken Breast)" className="input-field" value={form.name} onChange={e => setForm({...form, name: e.target.value})} required />
            <input type="number" placeholder="Quantity" className="input-field" value={form.quantity} onChange={e => setForm({...form, quantity: e.target.value})} required />
            <input type="text" placeholder="Unit (e.g., g, cups)" className="input-field" value={form.unit} onChange={e => setForm({...form, unit: e.target.value})} />
            <select className="input-field" value={form.category} onChange={e => setForm({...form, category: e.target.value})}>
              <option value="Produce">Produce</option>
              <option value="Protein">Protein</option>
              <option value="Dairy">Dairy</option>
              <option value="Grains">Grains</option>
              <option value="Pantry Items">Pantry Items</option>
            </select>
          </div>
          <div className="flex gap-2 justify-end">
            <button type="button" onClick={() => setShowForm(false)} className="btn-secondary">Cancel</button>
            <button type="submit" className="btn-primary">Save Item</button>
          </div>
        </form>
      )}

      <div className="glass-card overflow-hidden">
        <table className="w-full text-left text-sm">
          <thead className="bg-slate-50 dark:bg-slate-800/50 text-slate-500 dark:text-slate-400">
            <tr>
              <th className="px-6 py-4 font-medium">Item</th>
              <th className="px-6 py-4 font-medium">Category</th>
              <th className="px-6 py-4 font-medium">Quantity</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-slate-700">
            {pantryItems?.map(item => (
              <tr key={item.id} className="hover:bg-slate-50/50 dark:hover:bg-slate-800/50 transition-colors">
                <td className="px-6 py-4 font-medium">{item.name}</td>
                <td className="px-6 py-4 text-slate-500 dark:text-slate-400">
                  <span className="px-2.5 py-1 rounded-full text-xs font-medium bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                    {item.category}
                  </span>
                </td>
                <td className="px-6 py-4">{item.quantity} {item.unit}</td>
              </tr>
            ))}
            {(!pantryItems || pantryItems.length === 0) && (
              <tr>
                <td colSpan={3} className="px-6 py-8 text-center text-slate-500">No items in your pantry. Add some to start saving money!</td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
