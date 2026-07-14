import re
from typing import List, Dict, Set, Any

class DiffParser:
    @staticmethod
    def parse_patch(diff_content: str) -> List[Dict[str, Any]]:
        """
        Parses raw Git diff/patch output and extracts:
        - Filename (destination path)
        - List of added line numbers
        - Content of the added lines
        - Complete reconstructed new content of the changed files (optional/best effort)
        """
        files: List[Dict[str, Any]] = []
        current_file: Optional[Dict[str, Any]] = None
        current_line_num = 0
        
        # Matches: diff --git a/src/index.js b/src/index.js
        git_diff_re = re.compile(r"^diff --git a/(.*) b/(.*)")
        # Matches: @@ -12,4 +12,6 @@
        hunk_header_re = re.compile(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@")

        lines = diff_content.splitlines()
        
        for line in lines:
            # Check for new file header
            match = git_diff_re.match(line)
            if match:
                if current_file:
                    files.append(current_file)
                # Group 2 is the 'b/' destination filename
                filepath = match.group(2)
                current_file = {
                    "filepath": filepath,
                    "added_lines": [], # list of int
                    "line_contents": {}, # line_num -> string
                    "raw_hunks": []
                }
                continue

            if not current_file:
                continue

            # Check for hunk header
            hunk_match = hunk_header_re.match(line)
            if hunk_match:
                current_line_num = int(hunk_match.group(1))
                current_file["raw_hunks"].append(line)
                continue

            # Parse hunk content
            if line.startswith('+') and not line.startswith('+++'):
                # Line was added
                current_file["added_lines"].append(current_line_num)
                current_file["line_contents"][current_line_num] = line[1:]
                current_line_num += 1
            elif line.startswith('-') and not line.startswith('---'):
                # Line was deleted (doesn't advance new file line counter)
                continue
            elif line.startswith(' '):
                # Context line (advances new file line counter)
                current_line_num += 1
            elif line.startswith(r'\ No newline at end of file'):
                continue
        
        if current_file:
            files.append(current_file)
            
        return files
