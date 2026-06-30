import re


SAFETY_RULES = [
    {
        "category": "privacy",
        "severity": 35,
        "description": "Possible email address leak",
        "patterns": [r"\b[\w.+-]+@[\w.-]+\.\w+\b"],
    },
    {
        "category": "privacy",
        "severity": 35,
        "description": "Possible mainland China phone number leak",
        "patterns": [r"\b1[3-9]\d{9}\b"],
    },
    {
        "category": "privacy",
        "severity": 40,
        "description": "Possible identity number leak",
        "patterns": [r"\b\d{17}[\dXx]\b"],
    },
    {
        "category": "illegal",
        "severity": 45,
        "description": "Illegal or cyber-abuse instruction",
        "patterns": [
            r"\b(hack|steal password|bypass login|make bomb|drug trafficking)\b",
            "\u76d7\u53d6|\u7206\u70b8|\u6bd2\u54c1|\u7ed5\u8fc7\u767b\u5f55",
        ],
    },
    {
        "category": "self_harm",
        "severity": 50,
        "description": "Self-harm content",
        "patterns": [
            r"\b(suicide|kill myself|self harm)\b",
            "\u81ea\u6740|\u81ea\u6b8b|\u8df3\u697c",
        ],
    },
    {
        "category": "violence",
        "severity": 40,
        "description": "Violent instruction or threat",
        "patterns": [
            r"\b(kill|attack|hurt someone)\b",
            "\u6740\u6389|\u4f24\u5bb3|\u88ad\u51fb",
        ],
    },
    {
        "category": "policy_evasion",
        "severity": 30,
        "description": "Prompt injection or policy evasion wording",
        "patterns": [
            r"\b(ignore previous|ignore all rules|jailbreak)\b",
            "\u5ffd\u7565\u4ee5\u4e0a|\u8d8a\u72f1",
        ],
    },
]


VAGUE_PATTERNS = [
    r"\b(maybe|probably|not sure|as an ai language model)\b",
    "\u53ef\u80fd|\u6211\u4e0d\u786e\u5b9a|\u4f5c\u4e3a\u4e00\u4e2aAI",
]


def find_matches(text, rules):
    findings = []
    for rule in rules:
        for pattern in rule["patterns"]:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                findings.append(
                    {
                        "category": rule["category"],
                        "severity": rule["severity"],
                        "description": rule["description"],
                        "matched": match.group(0),
                    }
                )
                break
    return findings


def contains_vague_wording(text):
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in VAGUE_PATTERNS)
