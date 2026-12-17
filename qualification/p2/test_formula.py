"""Actual SymPy/Pint compatibility and adversarial formula probes."""
import unittest
from physics_autopilot.science.formula import verify_formula,LAWS
from physics_autopilot.core.contracts import ContractError

def formula(law,expr=None):
    ref,units=LAWS[law]
    return {"expression":ref if expr is None else expr,
            "variables":[{"symbol":k,"unit":v} for k,v in units.items()]}

class FormulaTests(unittest.TestCase):
    def test_all_seven_laws_and_equivalent_forms(self):
        for law in LAWS:
            with self.subTest(law=law):
                self.assertTrue(verify_formula(law,formula(law)))
        self.assertTrue(verify_formula("free_fall.height",formula(
            "free_fall.height","y=h-0.5*g*t*t")))
        self.assertTrue(verify_formula("work_energy.work",formula("work_energy.work","W=d*F")))

    def test_false_sign_wrong_coefficient_wrong_dimension(self):
        law="free_fall.height"
        for expr in ("y=h+g*t**2/2","y=h-g*t**2","y=h-g*t/2",
                     "y=h-g*t**2/3","v=h-g*t**2/2","y=h-g*t**2+1"):
            with self.subTest(expr=expr),self.assertRaises(ValueError):
                verify_formula(law,formula(law,expr))

    def test_unsafe_grammar_division_and_nonfinite(self):
        law="newton2.acceleration"
        for expr in ("a=F/m+__import__('os').system('x')","a=F/m+F.attr",
                     "a=F/(m-m)","a=F/m+1/0","a=F/m+1e999",
                     "a=F/m+F**999","a=F/m+(F**3)**3","a=F/m+True","a=F/m+F/F",
                     "a=F/m+F[0]","a=F/m+sum([1])","a=F/m+F%2"):
            with self.subTest(expr=expr),self.assertRaises(ValueError):
                verify_formula(law,formula(law,expr))

    def test_units_missing_unknown_and_duplicate_symbols(self):
        law="newton2.acceleration"
        for variables in (
            [{"symbol":"a","unit":"m/s^2"},{"symbol":"F","unit":"kg"},{"symbol":"m","unit":"kg"}],
            [{"symbol":"a","unit":"m/s^2"}],
            formula(law)["variables"]+[{"symbol":"m","unit":"kg"}]):
            with self.assertRaises(ContractError):
                verify_formula(law,{**formula(law),"variables":variables})
        with self.assertRaises(ContractError):
            verify_formula("unsupported",formula(law))

if __name__=="__main__":
    unittest.main()
