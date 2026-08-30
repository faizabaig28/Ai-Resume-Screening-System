import json
import os
import re


# ============================================================
# PATHS
# ============================================================

BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

SKILLS_FILE = os.path.join(
    BASE_DIR,
    "data",
    "skills.json"
)


# ============================================================
# LOAD SKILLS FROM skills.json
# ============================================================

def load_skills():
    """
    Load the list of skills from data/skills.json.

    The function supports:
    1. A simple list:
       ["Python", "Java", "SQL"]

    2. A dictionary containing a skills list:
       {"skills": ["Python", "Java", "SQL"]}

    3. A dictionary containing categories:
       {
           "programming": ["Python", "Java"],
           "web": ["HTML", "CSS"]
       }
    """

    if not os.path.exists(SKILLS_FILE):
        print("Skills file not found:")
        print(SKILLS_FILE)
        return []

    try:

        with open(
            SKILLS_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

    except json.JSONDecodeError:

        print("Error: skills.json contains invalid JSON.")
        return []

    except Exception as error:

        print("Error loading skills.json:")
        print(error)
        return []


    skills = []


    # --------------------------------------------------------
    # CASE 1: JSON is a simple list
    # --------------------------------------------------------

    if isinstance(data, list):

        skills = data


    # --------------------------------------------------------
    # CASE 2: JSON is a dictionary
    # --------------------------------------------------------

    elif isinstance(data, dict):

        # Example:
        # {"skills": ["Python", "Java", "SQL"]}

        if "skills" in data and isinstance(
            data["skills"],
            list
        ):

            skills = data["skills"]

        else:

            # Example:
            # {
            #     "programming": ["Python", "Java"],
            #     "web": ["HTML", "CSS"]
            # }

            for value in data.values():

                if isinstance(value, list):

                    skills.extend(value)


    # --------------------------------------------------------
    # CLEAN SKILL NAMES
    # --------------------------------------------------------

    cleaned_skills = []

    for skill in skills:

        if isinstance(skill, str):

            skill = skill.strip()

            if skill and skill not in cleaned_skills:

                cleaned_skills.append(skill)


    return cleaned_skills


# ============================================================
# NORMALIZE TEXT
# ============================================================

def normalize_text(text):
    """
    Normalize text so that skill matching becomes
    case-insensitive and more reliable.
    """

    if not text:
        return ""

    text = text.lower()

    # Replace common separators with spaces.
    text = text.replace("/", " ")
    text = text.replace("\\", " ")
    text = text.replace("-", " ")

    # Keep letters, numbers, +, # and spaces.
    text = re.sub(
        r"[^a-z0-9+#.\s]",
        " ",
        text
    )

    # Remove multiple spaces.
    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


# ============================================================
# CREATE SEARCH PATTERN
# ============================================================

def create_skill_pattern(skill):
    """
    Create a regular-expression pattern for a skill.

    Word boundaries prevent incorrect matches.

    For example:
        Java should match "Java"
        but shouldn't match "JavaScript".
    """

    normalized_skill = normalize_text(skill)

    if not normalized_skill:
        return None

    # Escape special regex characters.
    escaped_skill = re.escape(
        normalized_skill
    )

    # Allow spaces between words.
    escaped_skill = escaped_skill.replace(
        r"\ ",
        r"\s+"
    )

    pattern = (
        r"(?<![a-z0-9])"
        + escaped_skill
        + r"(?![a-z0-9])"
    )

    return pattern


# ============================================================
# EXTRACT SKILLS
# ============================================================

def extract_skills(resume_text):
    """
    Extract skills from resume text.

    Returns a list containing the skills found
    in the resume.
    """

    if not resume_text:

        return []


    skills = load_skills()

    if not skills:

        print("No skills available for matching.")
        return []


    normalized_resume = normalize_text(
        resume_text
    )


    found_skills = []


    for skill in skills:

        pattern = create_skill_pattern(
            skill
        )

        if pattern is None:
            continue


        try:

            if re.search(
                pattern,
                normalized_resume,
                re.IGNORECASE
            ):

                found_skills.append(skill)

        except re.error:

            # If an unusual skill causes a regex
            # problem, skip it instead of crashing.
            continue


    return found_skills


# ============================================================
# EXTRACT SKILLS WITH DETAILS
# ============================================================

def extract_skill_details(resume_text):
    """
    Return skill information that can later be used
    by the matching and scoring system.
    """

    found_skills = extract_skills(
        resume_text
    )

    return {
        "skills": found_skills,
        "skill_count": len(found_skills)
    }


# ============================================================
# TEST THE SKILL EXTRACTOR
# ============================================================

if __name__ == "__main__":

    print("=" * 60)
    print("AI RESUME SKILL EXTRACTOR")
    print("=" * 60)

    print()


    # --------------------------------------------------------
    # Load skills
    # --------------------------------------------------------

    available_skills = load_skills()

    print(
        f"Loaded {len(available_skills)} skills "
        "from skills.json."
    )

    print()


    if not available_skills:

        print(
            "No skills were loaded."
        )

        print(
            "Please check data/skills.json."
        )

    else:

        # ----------------------------------------------------
        # Ask for resume text
        # ----------------------------------------------------

        print(
            "Paste the extracted resume text below."
        )

        print(
            "When finished, press ENTER twice."
        )

        print()


        lines = []


        while True:

            try:

                line = input()

            except EOFError:

                break


            if line == "":

                # One empty line ends the input.
                break


            lines.append(line)


        resume_text = "\n".join(
            lines
        )


        # ----------------------------------------------------
        # Extract skills
        # ----------------------------------------------------

        found_skills = extract_skills(
            resume_text
        )


        # ----------------------------------------------------
        # Display results
        # ----------------------------------------------------

        print()
        print("=" * 60)
        print("EXTRACTED SKILLS")
        print("=" * 60)


        if found_skills:

            for number, skill in enumerate(
                found_skills,
                start=1
            ):

                print(
                    f"{number}. {skill}"
                )


        else:

            print(
                "No matching skills were found."
            )


        print()
        print(
            f"Total skills found: "
            f"{len(found_skills)}"
        )

        print(
            "=" * 60
        )