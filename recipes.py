"""Recipe Sharing Platform — Day 6 of 99 projects.

Original, dependency-free Python implementation: publish recipes with
ingredients, tags and difficulty; search by text, tag or ingredient;
rate and favourite; scale servings; save/load as JSON.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field, asdict
from pathlib import Path

DIFFICULTIES = ("easy", "medium", "hard")


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    if not slug:
        raise ValueError("title must contain letters or digits")
    return slug


@dataclass
class Ingredient:
    name: str
    quantity: float
    unit: str = ""

    def __post_init__(self):
        self.name = self.name.strip().lower()
        if not self.name:
            raise ValueError("ingredient name is required")
        if self.quantity <= 0:
            raise ValueError("ingredient quantity must be positive")

    def scaled(self, factor: float) -> "Ingredient":
        return Ingredient(self.name, round(self.quantity * factor, 3), self.unit)

    def __str__(self) -> str:
        qty = f"{self.quantity:g}"
        return f"{qty} {self.unit} {self.name}".replace("  ", " ").strip()


@dataclass
class Recipe:
    title: str
    author: str
    ingredients: list[Ingredient]
    steps: list[str]
    servings: int = 2
    minutes: int = 30
    difficulty: str = "easy"
    tags: list[str] = field(default_factory=list)
    ratings: list[int] = field(default_factory=list)
    favourites: int = 0

    def __post_init__(self):
        self.title = self.title.strip()
        self.author = self.author.strip()
        if not self.title or not self.author:
            raise ValueError("title and author are required")
        if not self.ingredients:
            raise ValueError("a recipe needs at least one ingredient")
        if not self.steps or not all(s.strip() for s in self.steps):
            raise ValueError("a recipe needs at least one non-empty step")
        if self.servings < 1:
            raise ValueError("servings must be at least 1")
        if self.minutes < 1:
            raise ValueError("minutes must be at least 1")
        if self.difficulty not in DIFFICULTIES:
            raise ValueError(f"difficulty must be one of {DIFFICULTIES}")
        self.tags = sorted({t.strip().lower() for t in self.tags if t.strip()})

    @property
    def slug(self) -> str:
        return slugify(self.title)

    @property
    def average_rating(self) -> float:
        return round(sum(self.ratings) / len(self.ratings), 2) if self.ratings else 0.0

    def rate(self, stars: int) -> float:
        if not 1 <= stars <= 5:
            raise ValueError("rating must be 1-5 stars")
        self.ratings.append(stars)
        return self.average_rating

    def scaled_ingredients(self, servings: int) -> list[Ingredient]:
        if servings < 1:
            raise ValueError("servings must be at least 1")
        factor = servings / self.servings
        return [i.scaled(factor) for i in self.ingredients]

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Recipe":
        data = dict(data)
        data["ingredients"] = [Ingredient(**i) for i in data["ingredients"]]
        return cls(**data)


class RecipeBook:
    """A small in-memory recipe sharing collection."""

    def __init__(self):
        self._recipes: dict[str, Recipe] = {}

    def __len__(self) -> int:
        return len(self._recipes)

    def publish(self, recipe: Recipe) -> Recipe:
        if recipe.slug in self._recipes:
            raise ValueError(f"a recipe titled {recipe.title!r} already exists")
        self._recipes[recipe.slug] = recipe
        return recipe

    def get(self, slug: str) -> Recipe:
        try:
            return self._recipes[slug]
        except KeyError:
            raise KeyError(f"no recipe with slug {slug!r}") from None

    def search(self, query: str = "", *, tag: str = "", ingredient: str = "",
               max_minutes: int | None = None, difficulty: str = "") -> list[Recipe]:
        q, tag, ingredient = query.strip().lower(), tag.strip().lower(), ingredient.strip().lower()
        out = []
        for r in self._recipes.values():
            if q and q not in r.title.lower() and q not in r.author.lower() \
                    and not any(q in t for t in r.tags):
                continue
            if tag and tag not in r.tags:
                continue
            if ingredient and not any(ingredient in i.name for i in r.ingredients):
                continue
            if max_minutes is not None and r.minutes > max_minutes:
                continue
            if difficulty and r.difficulty != difficulty:
                continue
            out.append(r)
        return sorted(out, key=lambda r: (-r.average_rating, -r.favourites, r.title))

    def favourite(self, slug: str) -> int:
        recipe = self.get(slug)
        recipe.favourites += 1
        return recipe.favourites

    def trending(self, limit: int = 5) -> list[Recipe]:
        ranked = sorted(self._recipes.values(),
                        key=lambda r: (-(r.favourites + len(r.ratings) * 2), -r.average_rating, r.title))
        return ranked[:limit]

    def shopping_list(self, plan: list[tuple[str, int]]) -> list[Ingredient]:
        """Aggregate scaled ingredients across recipes in a meal plan.

        plan is [(slug, servings), ...]; same ingredient+unit sums together.
        """
        totals: dict[tuple[str, str], float] = {}
        for slug, servings in plan:
            for ing in self.get(slug).scaled_ingredients(servings):
                key = (ing.name, ing.unit)
                totals[key] = round(totals.get(key, 0.0) + ing.quantity, 3)
        return [Ingredient(name, qty, unit)
                for (name, unit), qty in sorted(totals.items())]

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(
            [r.to_dict() for r in self._recipes.values()], indent=2), encoding="utf-8")

    @classmethod
    def load(cls, path: str | Path) -> "RecipeBook":
        book = cls()
        for item in json.loads(Path(path).read_text(encoding="utf-8")):
            book.publish(Recipe.from_dict(item))
        return book


def demo() -> RecipeBook:
    book = RecipeBook()
    pasta = book.publish(Recipe(
        "Garlic Butter Pasta", "Yug",
        [Ingredient("pasta", 200, "g"), Ingredient("garlic", 4, "cloves"),
         Ingredient("butter", 50, "g"), Ingredient("parmesan", 30, "g")],
        ["Boil pasta in salted water.", "Melt butter, fry garlic gently.",
         "Toss pasta through, top with parmesan."],
        servings=2, minutes=20, difficulty="easy", tags=["italian", "vegetarian", "quick"]))
    book.publish(Recipe(
        "Masala Oats", "Asha",
        [Ingredient("oats", 80, "g"), Ingredient("onion", 1), Ingredient("tomato", 2),
         Ingredient("garam masala", 1, "tsp")],
        ["Saute onion and tomato.", "Add oats and water, simmer 5 minutes."],
        servings=1, minutes=15, difficulty="easy", tags=["breakfast", "quick"]))
    curry = book.publish(Recipe(
        "Slow Chickpea Curry", "Yug",
        [Ingredient("chickpeas", 400, "g"), Ingredient("coconut milk", 400, "ml"),
         Ingredient("curry powder", 2, "tbsp")],
        ["Simmer everything 35 minutes.", "Serve over rice."],
        servings=4, minutes=45, difficulty="medium", tags=["vegan", "dinner"]))
    pasta.rate(5); pasta.rate(4); curry.rate(5)
    book.favourite(pasta.slug); book.favourite(pasta.slug); book.favourite(curry.slug)
    return book


if __name__ == "__main__":
    book = demo()
    print(f"{len(book)} recipes shared")
    for r in book.trending():
        print(f"- {r.title} by {r.author}: {r.average_rating} stars, "
              f"{r.favourites} favourites, {r.minutes} min, tags={','.join(r.tags)}")
    print("Quick recipes:", [r.title for r in book.search(tag="quick")])
    print("Pasta for 4:", [str(i) for i in book.get("garlic-butter-pasta").scaled_ingredients(4)])
