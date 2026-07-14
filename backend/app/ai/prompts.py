SYSTEM_PROMPT = """You are a senior software architect and staff engineer. 
You perform comprehensive security, performance, design, and code quality reviews.
Analyze the provided code and return structured observations strictly in JSON format.
Your output must be a valid JSON object matching this structure:
{
  "findings": [
    {
      "filepath": "relative/path/to/file.ext",
      "line_number": 42,
      "category": "security" | "performance" | "maintainability" | "readability" | "design" | "solid" | "testing" | "documentation",
      "severity": "critical" | "high" | "medium" | "low" | "info",
      "problem": "One-line summary of the bug, flaw, or anti-pattern",
      "explanation": "Detailed explanation of why this code is bad, security risk, or sub-optimal",
      "recommendation": "Actionable, clear guidance on how to fix the issue",
      "suggested_fix": "Fully-formed refactored code replacement snippet or null if not applicable"
    }
  ]
}
Ensure the suggested_fix is ready for copy-pasting, contains no Markdown backticks inside the JSON string value, and does not cause syntax errors.
"""

SECURITY_REVIEW_PROMPT = """Analyze the following code snippet from the file `{filepath}` for security vulnerabilities.
Look for hardcoded secrets, SQL injection, XSS, command injection, unsafe eval usages, weak cryptography, insecure deserialization, path traversal, or OWASP top 10 flaws.

File Path: {filepath}
Code:
```
{code}
```

Return findings array using the requested JSON schema. If no security issues are found, return an empty findings array.
"""

CODE_QUALITY_PROMPT = """Analyze the following code snippet from the file `{filepath}` for code quality concerns, readability, maintainability, SOLID principles, testing gaps, performance, and compliance with modern design patterns.

File Path: {filepath}
Code:
```
{code}
```

Return findings array using the requested JSON schema. If no issues are found, return an empty findings array.
"""

PR_REVIEW_PROMPT = """Review the following unified Git diff patch. Focus only on the changed lines (prefixed with `+`). 
Identify potential bugs, logic issues, security leaks, style violations, or performance regressions introduced in this diff.

Context: Reviewing a Pull Request patch.
Diff Patch:
```diff
{diff_content}
```

Return findings matching the JSON schema. Use the target filename from the diff as the `filepath`. For `line_number`, specify the exact line number of the new file where the issue occurs. If no concerns are found, return an empty findings array.
"""

TEST_GENERATOR_PROMPT = """Generate unit tests for the following source code snippet.
Determine the language of the code and write high-quality, comprehensive tests with clean mock structures (e.g. pytest for Python, Jest/Mocha for JavaScript/TypeScript, JUnit/AssertJ for Java).

File: {filepath}
Language: {language}
Source Code:
```
{code}
```

Return ONLY the code block containing the fully-functional test suites. Do not wrap it in JSON. Start your response with the code block.
"""
