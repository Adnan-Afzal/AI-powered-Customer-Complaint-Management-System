"""
Reference data for a (fictional, demo) API/FDF manufacturing site.

In a real deployment this would come from the Site Master File / facility
master data tables. For this assessment it's hard-coded so the AI
classification step has a fixed, valid set of options to choose from -
the same list the dropdown on the form is populated with.
"""

SITE_BLOCKS = [
    "Block A - Oral Solid Dosage (Tablets & Capsules)",
    "Block B - Sterile Injectables (Parenterals)",
    "Block C - Oral Liquids & Topicals",
    "Block D - Active Pharmaceutical Ingredient (API) Synthesis",
    "Block E - Packaging & Labeling",
]

NPM_OPTIONS = [
    "Primary packaging (blister/vial/foil)",
    "Secondary packaging (carton/label)",
    "Labeling / printed materials",
    "None identified",
]

RISK_LEVELS = ["Critical", "Major", "Minor"]
