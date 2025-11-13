"""Script to generate sample data files for recipes, meditations, and yoga asanas"""
import json
import os

def generate_recipes():
    """Generate sample recipe data"""
    recipes = []
    
    # Sample recipes covering different cuisines and dietary preferences
    sample_recipes = [
        {
            "name": "High-Protein Egg Scramble",
            "ingredients": ["3 eggs", "50g spinach", "1 tomato", "1 tbsp olive oil", "30g feta cheese", "salt", "pepper"],
            "instructions": [
                "Heat olive oil in a non-stick pan over medium heat",
                "Add chopped tomato and cook for 2 minutes",
                "Add spinach and cook until wilted",
                "Beat eggs with salt and pepper, pour into pan",
                "Scramble gently, add feta cheese at the end",
                "Serve hot"
            ],
            "prep_time_minutes": 5,
            "cook_time_minutes": 10,
            "servings": 1,
            "nutrition": {
                "calories": 350,
                "protein_g": 28,
                "carbs_g": 12,
                "fats_g": 22
            },
            "dietary_tags": ["Gluten-Free", "High-Protein"],
            "cuisine": "American",
            "difficulty": "Beginner"
        },
        {
            "name": "Quinoa Buddha Bowl",
            "ingredients": ["100g quinoa", "150g chickpeas", "100g kale", "1 avocado", "50g cherry tomatoes", "lemon juice", "tahini", "olive oil"],
            "instructions": [
                "Cook quinoa according to package instructions",
                "Drain and rinse chickpeas, season with olive oil and spices",
                "Massage kale with lemon juice",
                "Arrange quinoa, chickpeas, kale, sliced avocado, and tomatoes in a bowl",
                "Drizzle with tahini dressing",
                "Serve"
            ],
            "prep_time_minutes": 15,
            "cook_time_minutes": 20,
            "servings": 2,
            "nutrition": {
                "calories": 480,
                "protein_g": 18,
                "carbs_g": 55,
                "fats_g": 22
            },
            "dietary_tags": ["Vegetarian", "Vegan", "Gluten-Free"],
            "cuisine": "Mediterranean",
            "difficulty": "Intermediate"
        },
        {
            "name": "Grilled Chicken Salad",
            "ingredients": ["200g chicken breast", "100g mixed greens", "50g cucumber", "50g bell pepper", "30g almonds", "balsamic vinegar", "olive oil"],
            "instructions": [
                "Season chicken breast and grill for 6-8 minutes per side",
                "Let rest, then slice",
                "Combine mixed greens, sliced cucumber, bell pepper",
                "Top with sliced chicken and almonds",
                "Dress with balsamic vinaigrette",
                "Toss and serve"
            ],
            "prep_time_minutes": 10,
            "cook_time_minutes": 15,
            "servings": 1,
            "nutrition": {
                "calories": 420,
                "protein_g": 45,
                "carbs_g": 15,
                "fats_g": 18
            },
            "dietary_tags": ["Gluten-Free", "High-Protein", "Low-Carb"],
            "cuisine": "American",
            "difficulty": "Beginner"
        },
        {
            "name": "Vegetable Curry",
            "ingredients": ["200g mixed vegetables", "100ml coconut milk", "1 onion", "2 cloves garlic", "curry powder", "turmeric", "ginger", "rice"],
            "instructions": [
                "Sauté chopped onion, garlic, and ginger",
                "Add curry powder and turmeric, cook for 1 minute",
                "Add vegetables and cook for 5 minutes",
                "Pour in coconut milk, simmer for 15 minutes",
                "Serve over rice"
            ],
            "prep_time_minutes": 15,
            "cook_time_minutes": 25,
            "servings": 2,
            "nutrition": {
                "calories": 320,
                "protein_g": 8,
                "carbs_g": 45,
                "fats_g": 12
            },
            "dietary_tags": ["Vegetarian", "Vegan", "Gluten-Free"],
            "cuisine": "Indian",
            "difficulty": "Intermediate"
        },
        {
            "name": "Salmon Teriyaki Bowl",
            "ingredients": ["200g salmon fillet", "150g brown rice", "100g broccoli", "teriyaki sauce", "sesame seeds", "green onions"],
            "instructions": [
                "Cook brown rice according to package",
                "Steam broccoli until tender",
                "Pan-sear salmon skin-side down for 4 minutes, flip",
                "Brush with teriyaki sauce, cook 3 more minutes",
                "Serve salmon over rice with broccoli",
                "Garnish with sesame seeds and green onions"
            ],
            "prep_time_minutes": 10,
            "cook_time_minutes": 25,
            "servings": 1,
            "nutrition": {
                "calories": 580,
                "protein_g": 42,
                "carbs_g": 55,
                "fats_g": 20
            },
            "dietary_tags": ["Gluten-Free", "High-Protein"],
            "cuisine": "Asian",
            "difficulty": "Intermediate"
        }
    ]
    
    # Generate more recipes programmatically for variety
    base_recipes = [
        {
            "name": "Overnight Oats",
            "ingredients": ["50g oats", "150ml milk", "1 tbsp chia seeds", "50g berries", "honey"],
            "instructions": ["Mix oats, milk, and chia seeds", "Refrigerate overnight", "Top with berries and honey"],
            "prep_time_minutes": 5,
            "cook_time_minutes": 0,
            "servings": 1,
            "nutrition": {"calories": 280, "protein_g": 12, "carbs_g": 45, "fats_g": 8},
            "dietary_tags": ["Vegetarian"],
            "cuisine": "American",
            "difficulty": "Beginner"
        },
        {
            "name": "Greek Yogurt Parfait",
            "ingredients": ["200g Greek yogurt", "50g granola", "100g mixed berries", "honey"],
            "instructions": ["Layer yogurt and granola", "Top with berries", "Drizzle with honey"],
            "prep_time_minutes": 5,
            "cook_time_minutes": 0,
            "servings": 1,
            "nutrition": {"calories": 320, "protein_g": 25, "carbs_g": 42, "fats_g": 6},
            "dietary_tags": ["Vegetarian", "High-Protein"],
            "cuisine": "Mediterranean",
            "difficulty": "Beginner"
        },
        {
            "name": "Chicken Stir Fry",
            "ingredients": ["200g chicken", "200g mixed vegetables", "2 cloves garlic", "soy sauce", "ginger", "rice"],
            "instructions": ["Cook rice", "Stir-fry chicken until cooked", "Add vegetables and aromatics", "Season with soy sauce", "Serve over rice"],
            "prep_time_minutes": 15,
            "cook_time_minutes": 15,
            "servings": 2,
            "nutrition": {"calories": 450, "protein_g": 38, "carbs_g": 50, "fats_g": 10},
            "dietary_tags": ["High-Protein"],
            "cuisine": "Asian",
            "difficulty": "Intermediate"
        },
        {
            "name": "Mediterranean Pasta",
            "ingredients": ["100g whole wheat pasta", "50g olives", "50g feta", "100g cherry tomatoes", "olive oil", "basil"],
            "instructions": ["Cook pasta", "Sauté tomatoes", "Combine with pasta, olives, feta", "Dress with olive oil and basil"],
            "prep_time_minutes": 10,
            "cook_time_minutes": 15,
            "servings": 1,
            "nutrition": {"calories": 480, "protein_g": 18, "carbs_g": 65, "fats_g": 18},
            "dietary_tags": ["Vegetarian"],
            "cuisine": "Italian",
            "difficulty": "Beginner"
        },
        {
            "name": "Black Bean Tacos",
            "ingredients": ["150g black beans", "2 corn tortillas", "50g avocado", "50g salsa", "lime", "cilantro"],
            "instructions": ["Heat beans", "Warm tortillas", "Fill with beans", "Top with avocado, salsa, cilantro", "Squeeze lime"],
            "prep_time_minutes": 10,
            "cook_time_minutes": 5,
            "servings": 1,
            "nutrition": {"calories": 380, "protein_g": 16, "carbs_g": 58, "fats_g": 12},
            "dietary_tags": ["Vegetarian", "Vegan", "Gluten-Free"],
            "cuisine": "Mexican",
            "difficulty": "Beginner"
        }
    ]
    
    recipes.extend(sample_recipes)
    recipes.extend(base_recipes)
    
    # Expand with variations
    protein_sources = ["chicken", "tofu", "lentils", "turkey", "beef"]
    vegetables = ["broccoli", "spinach", "bell peppers", "zucchini", "carrots"]
    
    for i in range(490):  # Total 500 recipes
        protein = protein_sources[i % len(protein_sources)]
        veg = vegetables[i % len(vegetables)]
        recipe = {
            "name": f"{protein.title()} with {veg.title()} Bowl",
            "ingredients": [
                f"150g {protein}",
                f"200g {veg}",
                "100g brown rice",
                "1 tbsp olive oil",
                "garlic",
                "salt",
                "pepper"
            ],
            "instructions": [
                f"Cook {protein} until done",
                f"Sauté {veg}",
                "Cook rice",
                "Combine and season",
                "Serve hot"
            ],
            "prep_time_minutes": 10 + (i % 10),
            "cook_time_minutes": 15 + (i % 15),
            "servings": 1 + (i % 2),
            "nutrition": {
                "calories": 350 + (i % 300),
                "protein_g": 20 + (i % 30),
                "carbs_g": 40 + (i % 40),
                "fats_g": 10 + (i % 20)
            },
            "dietary_tags": ["High-Protein"] if protein != "tofu" else ["Vegetarian", "Vegan"],
            "cuisine": ["American", "Mediterranean", "Asian", "Indian"][i % 4],
            "difficulty": ["Beginner", "Intermediate", "Advanced"][i % 3]
        }
        recipes.append(recipe)
    
    return recipes


def generate_meditations():
    """Generate sample meditation data"""
    meditations = []
    
    categories = ["Stress Relief", "Sleep", "Focus", "Anxiety", "Loving-Kindness", "Body Scan", "Breath Awareness"]
    experience_levels = ["Beginner", "Intermediate", "Advanced"]
    durations = [5, 10, 15, 20, 30]
    
    base_scripts = {
        "Stress Relief": "Find a comfortable seated position. Close your eyes gently. Take three deep breaths, inhaling through your nose and exhaling through your mouth. Notice any tension in your body. Scan from head to toe, releasing tension with each exhalation. Return to normal breathing. Continue for the duration.",
        "Sleep": "Lie down comfortably. Close your eyes. Begin progressive muscle relaxation, starting with your toes. Tense each muscle group for 5 seconds, then release. Work your way up your body. Feel your body becoming heavy and relaxed. Let go of the day's thoughts. Drift into peaceful sleep.",
        "Focus": "Sit upright with a straight spine. Close your eyes. Bring attention to your breath. Count each exhalation from 1 to 10, then start over. When your mind wanders, gently return to counting. Build your focus muscle with each breath.",
        "Anxiety": "Find a comfortable position. Close your eyes. Place one hand on your heart, one on your belly. Breathe deeply, feeling your hands rise and fall. When anxious thoughts arise, acknowledge them without judgment, then return to your breath. You are safe in this moment.",
        "Loving-Kindness": "Sit comfortably. Close your eyes. Bring to mind someone you love. Silently repeat: 'May you be happy, may you be healthy, may you be safe, may you live with ease.' Then direct these wishes to yourself, then to all beings.",
        "Body Scan": "Lie down comfortably. Close your eyes. Bring awareness to your toes. Notice any sensations without judgment. Slowly move your attention up through your body: feet, legs, torso, arms, head. Rest in full-body awareness.",
        "Breath Awareness": "Sit comfortably. Close your eyes. Notice your natural breath. Don't change it, just observe. Notice the cool air on inhalation, warm air on exhalation. When distracted, gently return to the breath. Stay present with each cycle."
    }
    
    for i, category in enumerate(categories):
        for duration in durations:
            for level in experience_levels:
                meditation = {
                    "name": f"{category} - {duration} Minute",
                    "duration_minutes": duration,
                    "category": category,
                    "experience_level": level,
                    "script": base_scripts[category],
                    "audio_link": f"https://example.com/meditations/{category.lower().replace(' ', '-')}-{duration}min.mp3",
                    "benefits": [
                        f"Reduces {category.lower()}",
                        "Promotes relaxation",
                        "Improves mindfulness"
                    ]
                }
                meditations.append(meditation)
    
    return meditations


def generate_yoga_asanas():
    """Generate sample yoga asana data"""
    asanas = []
    
    base_asanas = [
        {
            "english_name": "Child's Pose",
            "sanskrit_name": "Balasana",
            "difficulty": "Beginner",
            "duration_seconds": 120,
            "video_link": "https://youtube.com/watch?v=example-balasana",
            "instructions": "Kneel on the floor, sit back on your heels. Extend your arms forward and rest your forehead on the mat. Breathe deeply.",
            "breathing": "Deep, slow breaths through the nose",
            "benefits": ["Relieves back tension", "Calms the mind", "Stretches hips"],
            "precautions": "Avoid if you have knee injuries",
            "modifications": "Place a pillow under your hips or between your thighs",
            "category": "Restorative"
        },
        {
            "english_name": "Downward-Facing Dog",
            "sanskrit_name": "Adho Mukha Svanasana",
            "difficulty": "Intermediate",
            "duration_seconds": 60,
            "video_link": "https://youtube.com/watch?v=example-adho-mukha",
            "instructions": "Start on hands and knees. Tuck your toes, lift your hips up and back. Form an inverted V shape. Press your hands into the mat.",
            "breathing": "Steady, even breaths",
            "benefits": ["Strengthens arms and legs", "Stretches hamstrings", "Energizes the body"],
            "precautions": "Avoid if you have wrist or shoulder injuries",
            "modifications": "Bend knees slightly or use blocks under hands",
            "category": "Strength"
        },
        {
            "english_name": "Warrior I",
            "sanskrit_name": "Virabhadrasana I",
            "difficulty": "Intermediate",
            "duration_seconds": 45,
            "video_link": "https://youtube.com/watch?v=example-warrior-1",
            "instructions": "Step one foot back, turn it out 45 degrees. Bend front knee to 90 degrees. Raise arms overhead. Keep back leg straight.",
            "breathing": "Breathe deeply, hold the pose",
            "benefits": ["Strengthens legs", "Opens hips", "Builds focus"],
            "precautions": "Avoid if you have knee or hip injuries",
            "modifications": "Reduce depth of lunge or use wall support",
            "category": "Strength"
        },
        {
            "english_name": "Tree Pose",
            "sanskrit_name": "Vrikshasana",
            "difficulty": "Beginner",
            "duration_seconds": 60,
            "video_link": "https://youtube.com/watch?v=example-tree",
            "instructions": "Stand on one foot. Place the other foot on inner thigh or calf (not knee). Bring hands to heart center or overhead.",
            "breathing": "Steady breathing, focus on a point",
            "benefits": ["Improves balance", "Strengthens legs", "Enhances focus"],
            "precautions": "Use wall support if needed",
            "modifications": "Place foot on ankle instead of thigh",
            "category": "Balance"
        },
        {
            "english_name": "Corpse Pose",
            "sanskrit_name": "Savasana",
            "difficulty": "Beginner",
            "duration_seconds": 300,
            "video_link": "https://youtube.com/watch?v=example-savasana",
            "instructions": "Lie flat on your back. Arms at your sides, palms up. Close your eyes. Relax completely. Let go of all effort.",
            "breathing": "Natural, relaxed breathing",
            "benefits": ["Deep relaxation", "Reduces stress", "Restores energy"],
            "precautions": "None",
            "modifications": "Place a pillow under your head or knees",
            "category": "Restorative"
        }
    ]
    
    asanas.extend(base_asanas)
    
    # Generate more asanas
    poses_data = [
        ("Mountain Pose", "Tadasana", "Beginner", "Standing"),
        ("Forward Fold", "Uttanasana", "Beginner", "Flexibility"),
        ("Cobra Pose", "Bhujangasana", "Beginner", "Backbend"),
        ("Warrior II", "Virabhadrasana II", "Intermediate", "Strength"),
        ("Triangle Pose", "Trikonasana", "Intermediate", "Flexibility"),
        ("Plank Pose", "Phalakasana", "Intermediate", "Strength"),
        ("Bridge Pose", "Setu Bandhasana", "Intermediate", "Backbend"),
        ("Seated Forward Bend", "Paschimottanasana", "Intermediate", "Flexibility"),
        ("Headstand", "Sirsasana", "Advanced", "Inversion"),
        ("Crow Pose", "Bakasana", "Advanced", "Balance")
    ]
    
    for english, sanskrit, difficulty, category in poses_data:
        asanas.append({
            "english_name": english,
            "sanskrit_name": sanskrit,
            "difficulty": difficulty,
            "duration_seconds": 30 + (len(asanas) % 90),
            "video_link": f"https://youtube.com/watch?v=example-{sanskrit.lower()}",
            "instructions": f"Practice {english} mindfully. Follow your instructor's guidance.",
            "breathing": "Deep, steady breaths",
            "benefits": [f"Improves {category.lower()}", "Enhances flexibility", "Builds strength"],
            "precautions": "Listen to your body",
            "modifications": "Adjust as needed for your level",
            "category": category
        })
    
    # Add more variations to reach 100+
    for i in range(85):
        asanas.append({
            "english_name": f"Yoga Pose {i+1}",
            "sanskrit_name": f"Asana{i+1}",
            "difficulty": ["Beginner", "Intermediate", "Advanced"][i % 3],
            "duration_seconds": 30 + (i % 120),
            "video_link": f"https://youtube.com/watch?v=example-asana{i+1}",
            "instructions": "Practice with awareness and proper alignment",
            "breathing": "Deep, steady breaths",
            "benefits": ["Improves flexibility", "Strengthens body", "Calms mind"],
            "precautions": "Practice safely",
            "modifications": "Modify as needed",
            "category": ["Flexibility", "Strength", "Balance", "Restorative"][i % 4]
        })
    
    return asanas


if __name__ == "__main__":
    # Create data directory
    os.makedirs("data", exist_ok=True)
    
    # Generate recipes
    print("Generating recipes...")
    recipes = generate_recipes()
    with open("data/recipes.json", "w", encoding="utf-8") as f:
        json.dump(recipes, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(recipes)} recipes")
    
    # Generate meditations
    print("Generating meditations...")
    meditations = generate_meditations()
    with open("data/meditations.json", "w", encoding="utf-8") as f:
        json.dump(meditations, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(meditations)} meditations")
    
    # Generate yoga asanas
    print("Generating yoga asanas...")
    asanas = generate_yoga_asanas()
    with open("data/yoga_asanas.json", "w", encoding="utf-8") as f:
        json.dump(asanas, f, indent=2, ensure_ascii=False)
    print(f"Generated {len(asanas)} yoga asanas")
    
    print("\nAll data files generated successfully!")

