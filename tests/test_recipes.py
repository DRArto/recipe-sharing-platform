import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from recipes import Ingredient, Recipe, RecipeBook, demo, slugify


def make(title="Soup", **kw):
    return Recipe(title, "Yug", [Ingredient("water", 500, "ml")], ["Boil."], **kw)

class TestRecipes(unittest.TestCase):
    def test_slugify(self): self.assertEqual(slugify("Garlic Butter Pasta!"), "garlic-butter-pasta")
    def test_validation(self):
        with self.assertRaises(ValueError): make(servings=0)
        with self.assertRaises(ValueError): make(difficulty="impossible")
        with self.assertRaises(ValueError): Ingredient("salt", 0)
        with self.assertRaises(ValueError): Recipe("X", "Y", [], ["step"])
    def test_duplicate_rejected(self):
        b = RecipeBook(); b.publish(make())
        with self.assertRaises(ValueError): b.publish(make())
    def test_search_filters(self):
        b = demo()
        self.assertEqual([r.title for r in b.search(tag="quick")],
                         ["Garlic Butter Pasta", "Masala Oats"])
        self.assertEqual([r.title for r in b.search(ingredient="chickpea")],
                         ["Slow Chickpea Curry"])
        self.assertEqual(len(b.search(max_minutes=20)), 2)
        self.assertEqual([r.title for r in b.search("asha")], ["Masala Oats"])
    def test_rating_and_favourite(self):
        b = demo(); r = b.get("masala-oats")
        self.assertEqual(r.rate(4), 4.0)
        with self.assertRaises(ValueError): r.rate(6)
        self.assertEqual(b.favourite("masala-oats"), 1)
    def test_scaling(self):
        scaled = demo().get("garlic-butter-pasta").scaled_ingredients(4)
        self.assertEqual(str(scaled[0]), "400 g pasta")
    def test_trending_order(self):
        self.assertEqual(demo().trending()[0].title, "Garlic Butter Pasta")
    def test_json_round_trip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "recipes.json"; demo().save(p)
            loaded = RecipeBook.load(p)
            self.assertEqual(len(loaded), 3)
            self.assertEqual(loaded.get("garlic-butter-pasta").average_rating, 4.5)
    def test_shopping_list_aggregates_and_scales(self):
        items = {str(i) for i in demo().shopping_list(
            [("garlic-butter-pasta", 4), ("masala-oats", 1)])}
        self.assertIn("400 g pasta", items)
        self.assertIn("80 g oats", items)
        b = RecipeBook()
        b.publish(Recipe("A", "Y", [Ingredient("rice", 100, "g")], ["Cook."]))
        b.publish(Recipe("B", "Y", [Ingredient("rice", 50, "g")], ["Cook."]))
        self.assertEqual([str(i) for i in b.shopping_list([("a", 2), ("b", 2)])],
                         ["150 g rice"])
    def test_shopping_list_empty_and_unknown(self):
        self.assertEqual(demo().shopping_list([]), [])
        with self.assertRaises(KeyError): demo().shopping_list([("nope", 1)])
    def test_missing_recipe(self):
        with self.assertRaises(KeyError): RecipeBook().get("nope")

if __name__ == "__main__":
    unittest.main()
