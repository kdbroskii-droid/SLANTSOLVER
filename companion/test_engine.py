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


    def test_quadratic_equation(self):
        result = analyse_question("maths", "Solve x^2 - 5*x + 6 = 0")
        self.assertIn("x = 2", result["answer"])
        self.assertIn("x = 3", result["answer"])

    def test_hcf(self):
        result = analyse_question("maths", "Find the HCF of 18 and 24")
        self.assertEqual(result["answer"], "HCF = 6")

    def test_fraction_simplification(self):
        result = analyse_question("maths", "Simplify the fraction 12/18")
        self.assertEqual(result["answer"], "2/3")

    def test_unit_conversion(self):
        result = analyse_question("maths", "Convert 250 cm to m")
        self.assertIn("2.5 m", result["answer"])

    def test_probability(self):
        result = analyse_question("maths", "Probability is 3 out of 8")
        self.assertIn("3/8", result["answer"])

    def test_pythagoras(self):
        result = analyse_question("maths", "Use Pythagoras with sides 3 and 4")
        self.assertIn("5", result["answer"])


if __name__ == "__main__":
    unittest.main()
