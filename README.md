# Recipe Sharing Platform

Day 6 of a 99-projects series — an original, dependency-free Python
implementation of a recipe sharing platform. No code copied from any
reference repository; the project list was inspiration only.

## Features

- Publish recipes with ingredients, steps, servings, time, difficulty and tags
- Validation: positive quantities, at least one ingredient/step, known difficulty
- Search by text, tag, ingredient, maximum minutes or difficulty
- 1–5 star ratings, favourites, and a trending ranking
- Scale ingredient quantities to a different number of servings
- Aggregate a shopping list across recipes, scaled per recipe
- Save/load the whole collection as JSON

## Run

```bash
python3 recipes.py
python3 -m unittest discover -s tests -v
```

Example output:

```text
3 recipes shared
- Garlic Butter Pasta by Yug: 4.5 stars, 2 favourites, 20 min, tags=italian,quick,vegetarian
```

See `examples/sample_recipes.json` for the JSON format.
