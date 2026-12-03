
import catalyst_detection.catalyst_detector as cd

print("Loaded module from:")
print(cd.__file__)

print("\nNumber of catalyst categories:")
print(len(cd.CATALYST_KEYWORDS))

print("\nInstitutional Adoption keywords:")
print(cd.CATALYST_KEYWORDS.get("Institutional Adoption"))

print("\nTesting individual keyword matching:")

tests = [
    ("tokenized money market fund", "tokenized money market fund"),
    ("cftc staff issue bitcoin reserve guidance", "cftc staff"),
    ("coldcard reveals bitcoin wallet flaw", "wallet flaw"),
    ("bitcoin rallies as nvidia surges", "bitcoin rallies"),
    ("czech authorities charge people over crypto casino", "crypto casino"),
]

for text, keyword in tests:
    print(
        f"{keyword}:",
        cd.keyword_present(text, keyword)
    )

print("\nFull classifier test:")

for text, _ in tests:
    print(text)
    print(cd.detect_catalysts(text))
    print()
