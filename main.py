import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
import sys
from datetime import datetime
import re
import requests


load_dotenv()

class EmpathethicCodeReviewer:
    def __init__(self):
        """Initialize the Empathetic Code Reviewer with Gemini API."""
        api_key = os.getenv('GEMINI_API_KEY')
        self.perplexity_api_key = os.getenv('PERPLEXITY_API_KEY')
        if not api_key:
            
            self.offline = True
            self.model = None
        else:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
            self.offline = False
    
    def create_empathetic_prompt(self, code_snippet, review_comments):
        """Create a detailed prompt for the AI to generate empathetic feedback."""
        
        prompt = f"""
You are an empathetic senior developer and mentor who excels at providing constructive code reviews. 
Your goal is to transform critical feedback into supportive, educational guidance that helps developers grow.

Code Snippet:
    
Original Review Comments:
{json.dumps(review_comments, indent=2)}

For each review comment, create a section with the following structure:

---
### Analysis of Comment: "[original comment]"

* **Positive Rephrasing:** Transform the original comment into encouraging, supportive feedback that acknowledges effort while suggesting improvement. Use phrases like "Great start!", "Nice logic here!", or "I can see what you're going for!"

* **The 'Why':** Explain the underlying software engineering principle (performance, readability, maintainability, convention) in simple terms. Help the developer understand the reasoning behind the suggestion.

* **Suggested Improvement:** Provide a concrete code example that demonstrates the recommended fix. Show, don't just tell.

* **Additional Resources:** If applicable, mention relevant documentation, style guides, or best practices (like PEP 8 for Python, algorithmic complexity concepts, etc.).

---

Guidelines for your response:
1. Be encouraging and supportive in tone
2. Focus on education and growth
3. Provide concrete examples
4. Explain the "why" behind each suggestion
5. Adjust tone based on comment severity (harsh comments need more gentle rephrasing)
6. End with a holistic summary that's encouraging

After all individual comment analyses, add:

## Overall Summary
Provide an encouraging summary that highlights the positive aspects of the code and frames the suggestions as opportunities for growth and learning.

Generate the complete markdown report now:
"""
        return prompt
    
    def generate_empathetic_review(self, code_snippet, review_comments):
        """Generate empathetic code review using Gemini AI."""
        try:
            if getattr(self, 'offline', False) or self.model is None:
                return self.generate_offline_review(code_snippet, review_comments)
            
            prompt = self.create_empathetic_prompt(code_snippet, review_comments)
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    top_p=0.8,
                    top_k=40,
                    max_output_tokens=2048,
                )
            )
            return response.text
            
        except Exception as e:
            
            return self.generate_offline_review(code_snippet, review_comments)

    def generate_offline_review(self, code_snippet, review_comments):
        """Generate a simple, local empathetic review without external API calls."""
        def classify_severity(comment: str) -> str:
            c = comment.lower()
            high_terms = ["terrible", "awful", "broken", "wrong", "never", "always", "useless", "inefficient", "security", "vulnerability", "bug"]
            medium_terms = ["bad", "poor", "not good", "should", "could", "optimize", "slow", "redundant"]
            if any(t in c for t in high_terms):
                return "high"
            if any(t in c for t in medium_terms):
                return "medium"
            return "low"

        def tone_prefix(sev: str) -> str:
            if sev == "high":
                return "You're on the right track. Let's gently refine this to boost quality and confidence."
            if sev == "medium":
                return "Nice progress so far! A few tweaks will make this even stronger."
            return "Great start! With a small adjustment, this can really shine."

        def resource_links(comment: str) -> list:
            return self.fetch_resource_links(comment)

        lines = []
        lines.append("## Code Snippet\n")
        lines.append("```\n" + code_snippet + "\n``" + "\n\n")
        high_count = 0
        med_count = 0
        low_count = 0
        for original in review_comments:
            sev = classify_severity(original)
            if sev == "high":
                high_count += 1
            elif sev == "medium":
                med_count += 1
            else:
                low_count += 1
            lines.append(f"---\n\n### Analysis of Comment: \"{original}\"\n")
            lines.append(f"- **Positive Rephrasing**: {tone_prefix(sev)}\n")
            lines.append("- **The 'Why'**: Clarifying intent and using idiomatic patterns improves readability, maintainability, and performance.\n")
            lines.append("- **Suggested Improvement**: Consider refactoring with clearer naming, simplified boolean checks, and combining passes over data when safe.\n")
            links = resource_links(original)
            lines.append("- **Additional Resources**:\n")
            for url in links:
                lines.append(f"  - {url}\n")
            lines.append("\n")
        lines.append("## Overall Summary\n")
        lines.append(
            "You're building the right solution. The feedback clusters around clarity (naming, boolean idioms) and small performance wins (fewer loops). "
        )
        lines.append(
            f"Addressing them will elevate the code’s readability and efficiency. Highlights: {high_count} high, {med_count} medium, {low_count} low-severity notes—each is actionable and manageable. Keep iterating; you're close to a polished result!\n"
        )
        return "".join(lines)

    def propose_improved_code(self, code_snippet: str) -> str:
        """Heuristically propose a more idiomatic version of the code snippet.

        Transformations (best effort, safe fallbacks):
        - Simplify boolean comparisons (== True/False, is True/False)
        - Improve loop variable name 'u' -> 'user' in common patterns
        - Convert common filter-then-append pattern into list comprehension
        """
        code = code_snippet

        # 1) Simplify boolean comparisons ... This will be according to the content in thejson file
        code = re.sub(r"\b([A-Za-z_][\w\.]*)\s*==\s*True\b", r"\1", code)
        code = re.sub(r"\b([A-Za-z_][\w\.]*)\s*is\s*True\b", r"\1", code)
        code = re.sub(r"\b([A-Za-z_][\w\.]*)\s*==\s*False\b", r"not \1", code)
        code = re.sub(r"\b([A-Za-z_][\w\.]*)\s*is\s*False\b", r"not \1", code)

        # 2) Improve variable e.g. name 'u' -> 'user' in for-loops and attribute access ....This will be according to the content in thejson file
        code = re.sub(r"(for)\s+u\s+(in\s+[A-Za-z_][\w\.]*)", r"\1 user \2", code)
        code = re.sub(r"\bu\.([A-Za-z_][\w]*)", r"user.\1", code)
        code = re.sub(r"results\.append\(u\)", "results.append(user)", code)

        # 3) Convert filter-then-append to list comprehension when pattern is detected
        # e.g. Pattern: results = [] ... for <var> in <iter>:\n    if <cond>:\n        results.append(<var>) ... return results... pattern will be recognised according to the content in thejson file
        pattern = re.compile(
            r"results\s*=\s*\[\]\s*\n\s*for\s+([A-Za-z_][\w]*)\s+in\s+([A-Za-z_][\w\.]*)\s*:\s*\n\s*if\s+(.+?)\s*:\s*\n\s*results\.append\(\1\)\s*\n\s*return\s+results",
            re.DOTALL
        )

        def to_list_comp(match: re.Match) -> str:
            var_name = match.group(1)
            iterable = match.group(2)
            condition = match.group(3).strip()
            # Normalize indentation minimally; keep simple one-level body
            return f"results = [{var_name} for {var_name} in {iterable} if {condition}]\n    return results"

        code = re.sub(pattern, to_list_comp, code)

        return code

    # ===== Perplexity integration for resource links =====
    def _perplexity_chat(self, prompt: str) -> dict:
        if not self.perplexity_api_key:
            raise RuntimeError("PERPLEXITY_API_KEY not set")
        url = "https://api.perplexity.ai/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.perplexity_api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": "pplx-70b-online",
            "messages": [
                {"role": "system", "content": "Return 3-4 authoritative links only, one per line."},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 400,
            "temperature": 0.0,
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=20)
        resp.raise_for_status()
        return resp.json()

    def fetch_resource_links(self, comment: str) -> list:
        topic = comment.strip()
        query = (
            "Provide 3-4 official documentation links ONLY (language/vendor official docs, standards specs). "
            "Topic: '" + topic + "'. Return bare URLs only, one per line. Prefer: peps.python.org, docs.python.org, developer.mozilla.org, typescriptlang.org, nodejs.org, doc.rust-lang.org, go.dev, kotlinlang.org/docs, docs.oracle.com, swift.org, dart.dev, wikipedia.org (only for theory)."
        )
        try:
            data = self._perplexity_chat(query)
            links = []
            choices = data.get("choices", [])
            if choices:
                content = choices[0].get("message", {}).get("content", "")
                for line in content.splitlines():
                    u = line.strip().split()[0]
                    if u.startswith("http://") or u.startswith("https://"):
                        links.append(u)
            # Deduplicate and cap
            dedup = []
            for u in links:
                if u not in dedup:
                    dedup.append(u)
            # Filter to authoritative docs only
            filtered = [u for u in dedup if self._is_authoritative_url(u)]
            if filtered:
                return filtered[:4]
            if dedup:
                return dedup[:2]  # return a couple even if not filtered, will be complemented by fallback
            # Fall back if empty
            return self._resource_fallback(comment)
        except Exception:
            return self._resource_fallback(comment)

    def _resource_fallback(self, comment: str) -> list:
        c = comment.lower()
        links = []
        if any(k in c for k in ["name", "variable", "u "]):
            links.append("https://peps.python.org/pep-0008/#naming-conventions")
        if "boolean" in c or "== true" in c or "== false" in c:
            links.append("https://peps.python.org/pep-0008/#programming-recommendations")
        if "loop" in c or "inefficient" in c or "performance" in c or "reduce" in c:
            links.append("https://en.wikipedia.org/wiki/Big_O_notation")
        if "list" in c or "comprehension" in c:
            links.append("https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions")
        if "error" in c or "exception" in c:
            links.append("https://docs.python.org/3/tutorial/errors.html")
        if "var" in c or "const" in c or "let" in c:
            links.append("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Statements/let")
        if "reduce" in c and "javascript" in c:
            links.append("https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Array/reduce")
        if not links:
            links.append("https://developer.mozilla.org/en-US/docs/MDN/Guidelines/Code_guidelines/Python")
        return links

    def _is_authoritative_url(self, url: str) -> bool:
        try:
            from urllib.parse import urlparse
            host = urlparse(url).netloc.lower()
        except Exception:
            return False
        domains = [
            "peps.python.org",
            "docs.python.org",
            "developer.mozilla.org",
            "typescriptlang.org",
            "nodejs.org",
            "doc.rust-lang.org",
            "go.dev",
            "pkg.go.dev",
            "kotlinlang.org",
            "docs.oracle.com",
            "swift.org",
            "dart.dev",
            "wikipedia.org",
            "pip.pypa.io",
            "packaging.python.org",
            "docs.djangoproject.com",
            "flask.palletsprojects.com",
        ]
        return any(host.endswith(d) for d in domains)
    
    def process_review_request(self, input_data):
        """Process a code review request and return empathetic feedback."""
        if isinstance(input_data, str):
            try:
                input_data = json.loads(input_data)
            except json.JSONDecodeError as e:
                return f"Error parsing JSON input: {str(e)}"
        
        if not isinstance(input_data, dict):
            return "Input must be a JSON object with 'code_snippet' and 'review_comments' keys"
        
        code_snippet = input_data.get('code_snippet', '')
        review_comments = input_data.get('review_comments', [])
        
        if not code_snippet:
            return "Error: 'code_snippet' is required"
        
        if not review_comments:
            return "Error: 'review_comments' list is required"
        
        return self.generate_empathetic_review(code_snippet, review_comments)

def main():
    """Main function to run the Empathetic Code Reviewer."""
    print("🤖 Empathetic Code Reviewer")
    print("Transforming Critical Feedback into Constructive Growth")
    print("=" * 60)
    
    reviewer = EmpathethicCodeReviewer()
    
    # Example usage
    sample_input = {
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
    
    # Check if input file is provided
    if len(sys.argv) > 1:
        input_file = sys.argv[1]
        try:
            with open(input_file, 'r') as f:
                sample_input = json.load(f)
            print(f"File Loaded input from: {input_file}")
        except Exception as e:
            print(f" Error loading file: {e}")
            print(" Using default example instead...")
    else:
        print(" Using default example (provide JSON file as argument to use custom input)")
    
    print("\n🔍 Processing code review...")
    result = reviewer.process_review_request(sample_input)
    
    print("\n" + "=" * 60)
    print("📋 EMPATHETIC CODE REVIEW REPORT")
    print("=" * 60)
    print(result)
    
    # Save output to file
    output_file = "empathetic_review_output.md"
    try:
        with open(output_file, 'w') as f:
            f.write("# Empathetic Code Review Report\n\n")
            f.write(f"**Generated on:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S %Z')}\n\n")
            f.write("---\n\n")
            f.write(result)
            #  Improved Code section
            try:
                improved_code = reviewer.propose_improved_code(sample_input.get('code_snippet', ''))
                if improved_code:
                    f.write("\n\n## Proposed Improved Code\n\n")
                    f.write("```python\n")
                    f.write(improved_code)
                    f.write("\n```\n")
            except Exception:
                pass
            # Resources links per comment
            try:
                comments = sample_input.get('review_comments', [])
                if comments:
                    f.write("\n\n## Additional Resources (Official Documentation)\n\n")
                    for idx, c in enumerate(comments, start=1):
                        f.write(f"### Resources {idx}\n\n")
                        try:
                            links = reviewer.fetch_resource_links(c)
                        except Exception:
                            links = []
                        if links:
                            for u in links:
                                f.write(f"- {u}\n")
                        else:
                            f.write("- No links found.\n")
                        f.write("\n")
            except Exception:
                pass
        print(f"\n💾 Report saved to: {output_file}")
    except Exception as e:
        print(f"\n Error saving report: {e}")

if __name__ == "__main__":
    main()
