export interface User {
  id: string;
  name: string;
  email?: string;
  created_at: string;
}

export interface Profile {
  id: string;
  user_id: string;
  phone_number?: string;
  age?: number;
  gender?: string;
  height?: number;
  weight?: number;
  goal_weight?: number;
  activity_level: string;
  health_goals: string[];
  diet_type: string;
  food_allergies: string[];
  food_sensitivities: string[];
  medical_dietary_restrictions: string[];
  budget?: number;
  cooking_skill: string;
  meal_prep_preference: string;
  favorite_foods: string[];
  disliked_foods: string[];
  target_calories?: number;
  target_protein?: number;
  target_carbs?: number;
  target_fats?: number;
  preferences: Record<string, unknown>;
}

export interface Goal {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  category: string;
  target_value?: number;
  current_value: number;
  unit?: string;
  status: string;
  progress: number;
  priority?: number;
  deadline?: string;
}

export interface PlanItem {
  id: string;
  title: string;
  time_slot: string;
  recipe: Recipe;
}

export interface DailyPlan {
  day: number;
  items: PlanItem[];
}

export interface Plan {
  id: string;
  user_id: string;
  plan_type: string;
  title: string;
  description: string;
  weekly_plan: DailyPlan[];
  estimated_cost: number;
  reuse_score: number;
  waste_score: number;
}

export interface Recipe {
  id: string;
  title: string;
  description: string;
  ingredients_json: { name: string; quantity: number; unit: string }[];
  servings: number;
  calories: number;
  protein: number;
  carbs: number;
  fat: number;
  prep_time: number;
  cook_time: number;
  difficulty: string;
  diet_tags: string[];
  allergen_tags: string[];
  estimated_cost: number;
}

export interface PantryItem {
  id: string;
  user_id: string;
  name: string;
  quantity?: number;
  unit?: string;
  category?: string;
  expiration_date?: string;
}

export interface ShoppingList {
  categories: Record<string, { name: string; quantity: number; unit: string }[]>;
  estimated_total_cost: number;
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  reasoning?: string;
  intent?: string;
  created_at: string;
  session_id?: string;
}

export interface ChatResponse {
  message: string;
  session_id: string;
  intent: string;
  context_used: boolean;
}

export interface Analytics {
  total_conversations: number;
  total_goals: number;
  completed_goals: number;
  active_plans: number;
  engagement_score: number;
  reuse_score: number;
  waste_reduction: number;
  goal_compliance: number;
  nutrition_quality: number;
}
