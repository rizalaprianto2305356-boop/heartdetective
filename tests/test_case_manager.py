from modules.case_manager import CaseManager

print("=" * 60)
print("HEART DETECTIVE")
print("Testing Case Manager")
print("=" * 60)

manager = CaseManager()

case = manager.load_case("CASE001")

print("\nPATIENT")
print("-" * 40)

print("Name :", case.patient["name"])
print("Age :", case.patient["age"])
print("Gender :", case.patient["gender"])

print("\nCASE")
print("-" * 40)

print("Title :", case.metadata["title"])
print("Difficulty :", case.metadata["difficulty"])

print("\nSTORY")
print("-" * 40)

print(case.story["description"])

print("\nECG")
print("-" * 40)

print("Shape :", case.ecg_signal.shape)

print("Min :", case.ecg_signal.min())

print("Max :", case.ecg_signal.max())

print("\nLEARNING")
print("-" * 40)

print(case.learning["objectives"])

print("\nSUCCESS")
print("=" * 60)