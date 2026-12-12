import unittest

from engine import analyse_question


class EngineTests(unittest.TestCase):
    def test_arithmetic(self):
        result = analyse_question("maths", "What is 12 * (3 + 2)?")
        self.assertIn("60", result["answer"])

    def test_linear_equation(self):
        result = analyse_question("maths", "Solve 2*x + 3 = 11")
        self.assertEqual(result["answer"], "x = 4")

    def test_percentage(self):
        result = analyse_question("maths", "What is 25% of 80?")
        self.assertIn("20", result["answer"])

    def test_ratio(self):
        result = analyse_question("maths", "Share 60 in the ratio 2:3")
        self.assertIn("24", result["answer"])
        self.assertIn("36", result["answer"])

    def test_reader_uses_passage(self):
        result = analyse_question("reader", "Why did Mia leave?", "Mia left the house because the storm was getting worse. She took her coat.")
        self.assertIn("storm", result["answer"].lower())

    def test_science_reference(self):
        result = analyse_question("science", "Explain photosynthesis")
        self.assertIn("glucose", result["answer"].lower())


if __name__ == "__main__":
    unittest.main()
