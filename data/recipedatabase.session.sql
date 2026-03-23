-- RAW TABLE
CREATE TABLE raw (
    recipe_id UUID PRIMARY KEY,
    source JSONB,
    created_at TIMESTAMP DEFAULT NOW()
);
-- ERROR TABLE
CREATE TABLE error (
    error_id SERIAL PRIMARY KEY,
    created_at TIMESTAMP DEFAULT NOW(),
    error_msg TEXT NOT NULL,
    url TEXT
);
-- RECIPE TABLE
CREATE TABLE recipe (
    recipe_id UUID PRIMARY KEY,
    author TEXT,
    canonical_url TEXT,
    category TEXT,
    cook_time TEXT,
    cooking_method TEXT,
    cuisine TEXT,
    description TEXT,
    dietary_restrictions TEXT,
    host TEXT,
    image TEXT,
    instructions_list TEXT,
    -- comma separated list
    keywords TEXT,
    -- comma separated list (or consider TEXT[] below)
    language TEXT,
    prep_time TEXT,
    ratings TEXT,
    ratings_count TEXT,
    reviews TEXT,
    site_name TEXT,
    title TEXT,
    total_time TEXT,
    yields TEXT,
    url TEXT UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
-- DISPLAY_INGREDIENTS TABLE
-- Option 1: Store as comma-separated string
CREATE TABLE display_ingredients (
    id UUID PRIMARY KEY,
    recipe_id UUID REFERENCES recipe(recipe_id) ON DELETE CASCADE,
    ingredient_string TEXT -- comma separated list of ingredients
);
-- Option 2: Store each ingredient as its own record (recommended)
-- NUTRIENTS TABLE
CREATE TABLE nutrients (
    recipe_id UUID PRIMARY KEY REFERENCES recipe(recipe_id) ON DELETE CASCADE,
    calories NUMERIC,
    carbohydrate_content NUMERIC,
    -- stored as numeric, units documented separately
    cholesterol_content NUMERIC,
    fat_content NUMERIC,
    fiber_content NUMERIC,
    net_carb_content NUMERIC,
    protein_content NUMERIC,
    saturated_fat_content NUMERIC,
    serving_size TEXT,
    -- doesn't need suffix (e.g., "1 cup", "100g")
    sodium_content NUMERIC,
    sugar_content NUMERIC,
    trans_fat_content NUMERIC,
    type TEXT,
    -- doesn't need suffix (e.g., "nutrition", "serving info")
    unsaturated_fat_content NUMERIC
);