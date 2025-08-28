"""Lightweight examples to exercise `EmpathethicCodeReviewer`.

Run this module directly to generate two markdown files with the model's
responses for the included Python and JavaScript snippets. Designed as a
smoke test rather than strict assertions.
"""

import json
from main import EmpathethicCodeReviewer

def test_basic_functionality():
    """Test basic functionality with sample data.

    Creates a reviewer instance, iterates two representative test cases, prints
    the generated review to stdout, and saves per-case markdown outputs.
    """
    reviewer = EmpathethicCodeReviewer()
    
    test_cases = [
        {
            "name": "Python List Processing",
            "input": {
                "code_snippet": """def get_active_users(users):
    results = []
    for u in users:
        if u.is_active == True and u.profile_complete == True:
            results.append(u)
    return results""",
                "review_comments": [
                    "This is inefficient. Don't loop twice conceptually.",
                    "Variable 'u' is a bad name.",
                    "Boolean comparison '== True' is redundant."
                ]
            }
        },
        {
            "name": "JavaScript Function",
            "input": {
                "code_snippet": """function calculateTotal(items) {
    var total = 0;
    for (var i = 0; i < items.length; i++) {
        total += items[i].price;
    }
    return total;
}""",
                "review_comments": [
                    "Use const/let instead of var",
                    "This could be a one-liner with reduce",
                    "No error handling for invalid items"
                ]
            }
        }
    ]
    
    for i, test_case in enumerate(test_cases):
        print(f"\n{'='*50}")
        print(f"TEST CASE {i+1}: {test_case['name']}")
        print(f"{'='*50}")
        
        # Generate the empathetic review markdown
        result = reviewer.process_review_request(test_case['input'])
        print(result)
        
        # Save individual test results for quick visual inspection
        with open(f"test_output_{i+1}.md", 'w') as f:
            f.write(f"# Test Case {i+1}: {test_case['name']}\n\n")
            f.write(result)

if __name__ == "__main__":
    # Running this file directly performs the smoke tests.
    test_basic_functionality()
