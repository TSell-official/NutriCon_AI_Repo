const fs = require('fs');
const path = require('path');

const categories = ['high protein', 'budget meals', 'vegetarian', 'vegan', 'mediterranean', 'keto', 'quick meals', 'meal prep meals'];
const proteins = ['Chicken Breast', 'Salmon', 'Tofu', 'Black Beans', 'Lentils', 'Ground Turkey', 'Eggs', 'Greek Yogurt'];
const bases = ['Brown Rice', 'Quinoa', 'Sweet Potato', 'Whole Wheat Pasta', 'Zucchini Noodles', 'Cauliflower Rice'];
const veggies = ['Broccoli', 'Spinach', 'Bell Peppers', 'Asparagus', 'Kale', 'Carrots', 'Cherry Tomatoes'];
const fats = ['Avocado', 'Olive Oil', 'Almonds', 'Walnuts', 'Chia Seeds', 'Peanut Butter'];

function generateRecipes(count) {
    const recipes = [];
    for (let i = 1; i <= count; i++) {
        const isVegan = i % 5 === 0;
        const isKeto = i % 6 === 0;
        
        const p = isVegan ? proteins[2 + (i % 3)] : proteins[i % proteins.length];
        const b = isKeto ? bases[4 + (i % 2)] : bases[i % bases.length];
        const v = veggies[i % veggies.length];
        const f = fats[i % fats.length];
        
        const title = `${p} and ${v} Bowl with ${b}`;
        
        // Randomize macros slightly based on ingredients
        const calories = 300 + (i * 7 % 400);
        const protein = isVegan ? 15 + (i % 15) : 25 + (i % 30);
        const carbs = isKeto ? 5 + (i % 10) : 30 + (i % 40);
        const fat = 10 + (i % 20);
        
        const tags = [];
        if (isVegan) { tags.push('vegan', 'vegetarian'); }
        if (isKeto) { tags.push('keto'); }
        if (protein > 30) { tags.push('high protein'); }
        if (calories < 400) { tags.push('budget meals'); }
        
        const recipe = {
            id: `rec_${i.toString().padStart(3, '0')}`,
            title: title,
            description: `A delicious and healthy ${tags.join(', ')} meal featuring ${p.toLowerCase()} and fresh ${v.toLowerCase()}.`,
            ingredients_json: [
                { name: p, quantity: 150, unit: 'g' },
                { name: b, quantity: 100, unit: 'g' },
                { name: v, quantity: 100, unit: 'g' },
                { name: f, quantity: 15, unit: 'g' }
            ],
            servings: 1 + (i % 4), // 1 to 4 servings
            calories: calories,
            protein: protein,
            carbs: carbs,
            fat: fat,
            prep_time: 10 + (i % 20),
            cook_time: 15 + (i % 30),
            difficulty: i % 2 === 0 ? 'easy' : 'medium',
            diet_tags: tags.length ? tags : ['general healthy eating'],
            allergen_tags: [],
            estimated_cost: parseFloat((3.5 + (i % 5)).toFixed(2))
        };
        recipes.push(recipe);
    }
    return recipes;
}

const recipes = generateRecipes(100);

const datasetsDir = path.join(__dirname, 'datasets');
if (!fs.existsSync(datasetsDir)) {
    fs.mkdirSync(datasetsDir, { recursive: true });
}

fs.writeFileSync(path.join(datasetsDir, 'recipes.json'), JSON.stringify(recipes, null, 2));
console.log(`Generated ${recipes.length} recipes to datasets/recipes.json`);
