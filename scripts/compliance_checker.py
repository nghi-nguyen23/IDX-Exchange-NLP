class ComplianceChecker:
    def __init__(self):
        self.prohibited_patterns = {
            "familial": {
                "no children": "error",
                "adults only": "error",
                "perfect for singles": "warning"
            },
            "disability": {
                "no wheelchairs": "error",
                "must be able-bodied": "error"
            },
            "race": {
                "white neighborhood": "error",
                "ethnic": "info",
                "diverse area": "warning"
            },
            "religion": {
                "christian community": "error",
                "jewish neighborhood": "error"
            }
        }

    def check_listing(self, text):
        violations = []
        text_lower = text.lower()

        for category, patterns in self.prohibited_patterns.items():
            for pattern, severity in patterns.items():
                if pattern in text_lower:
                    violations.append({
                        "category": category,
                        "pattern": pattern,
                        "severity": severity,
                        "message": f"Potential Fair Housing issue: {pattern}"
                    })

        return {
            "compliant": len(violations) == 0,
            "violations": violations
        }