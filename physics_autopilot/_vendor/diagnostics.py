# Derived from showlab/Code2Video @ 637509294e936b231d220bb555cf74eeedcb9dfd, src/scope_refine.py, lines 260-312.
# MIT license: third_party/licenses/C2V.txt. Selected functions only; not an upstream runtime.
import re
from typing import Dict, Tuple, List

class ErrorClassifier:
    def __init__(self):
        self.common_fixes = self._load_common_fixes()
        self.error_patterns = self._load_error_patterns()

    def _load_common_fixes(self) -> Dict[str, str]:
        """Load common error fix patterns"""
        return {
            "AttributeError": "Object property error. Check the method name and property name",
            "NameError": "The variable is undefined. Check the variable declaration and scope",
            "TypeError": "Type error. Check the parameter type and quantity",
            "ImportError": "Import error. Check the module name and version compatibility",
            "ValueError": "The value is incorrect. Check the validity of the parameter value",
            "IndexError": "Index error. Check the list/array boundary",
            "KeyError": "Key error. Check the existence of the dictionary key",
        }

    def _load_error_patterns(self) -> Dict[str, Dict]:
        """Load error patterns and corresponding fix strategies"""
        return {
            "manim_import_error": {
                "pattern": r"No module named.*manim",
                "fix": "Make sure to import correctly: from manim import *",
            },
            "scene_method_error": {
                "pattern": r"'.*Scene'.*has no attribute",
                "fix": "Check the method names of the Scene class to ensure that the correct Manim API is used",
            },
            "mobject_error": {
                "pattern": r".*Mobject.*has no attribute",
                "fix": "Check the methods and properties of Mobject to ensure version compatibility",
            },
            "animation_error": {"pattern": r".*Animation.*", "fix": "Check the parameters and usage of the animation class"},
            "syntax_error": {"pattern": r"SyntaxError|IndentationError", "fix": "Fix grammar errors and indentation issues"},
        }

    def classify_error(self, error_msg: str) -> Tuple[str, str, List[str]]:
        """Classify errors and provide fix suggestions"""
        error_type = "Unknown"
        error_category = "general"
        suggestions = []

        # Extract error type
        for err_type in self.common_fixes.keys():
            if err_type in error_msg:
                error_type = err_type
                suggestions.append(self.common_fixes[err_type])
                break

        # Match specific error patterns
        for category, pattern_info in self.error_patterns.items():
            if re.search(pattern_info["pattern"], error_msg, re.IGNORECASE):
                error_category = category
                suggestions.append(pattern_info["fix"])
                break

        return error_type, error_category, suggestions
