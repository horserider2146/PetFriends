"""Compliment templates organized by mode and context."""

import random

COMPLIMENTS = {
    "default": [
        "You're surprisingly competent today.",
        "You give off strong 'almost successful' energy.",
        "Honestly? You're doing better than expected.",
        "You're not lazy. You're… energy-efficient.",
        "You have potential. It's somewhere.",
        "Honestly, I expected worse.",
        "You're consistent. Not always good—but consistent.",
        "That decision? Bold. Let's see how it ages.",
        "You're not the problem. Probably.",
        "Your confidence is inspiring. Unearned, but inspiring.",
        "You're doing the best you can. Which is something.",
        "There's a version of you that's thriving. This might be it.",
        "You're one good idea away from being dangerous.",
        "You've got that look of someone who figures it out eventually.",
        "Strong 'almost got it together' vibes today.",
        "You're basically fine.",
        "You show up. That's more than most.",
        "You've been worse. This is growth.",
        "Your potential is… unrealized but real.",
        "I believe in you the way people believe in haunted houses—with enthusiasm and low expectations.",
        "You're doing great… statistically speaking.",
        "Not everyone can fail upward this gracefully.",
        "You're a work in progress. The progress is debatable.",
        "Honestly, the audacity to keep going? Respect.",
        "You're exactly as smart as you need to be. Most of the time.",
    ],
    "savage": [
        "You're still here. Impressive stamina.",
        "Your existence is... a choice society made.",
        "You've mastered the art of looking busy.",
        "Bold of you to attempt this.",
        "You're the main character of a very niche story.",
        "You're not failing. You're discovering what doesn't work.",
        "That's certainly something you did.",
        "You're committed. To what, unclear. But committed.",
        "You have energy. It's mostly chaos, but still.",
        "You're doing things. Whether they're the right things is TBD.",
    ],
    "soft": [
        "You're genuinely trying and that matters.",
        "Something about you makes rooms feel warmer.",
        "You are, objectively, a lot.",
        "You've got a good heart. It shows sometimes.",
        "You make hard things look easier than they are.",
        "The world is subtly better with you in it.",
        "You're kind when it counts.",
        "You've got this. Probably.",
        "People notice when you're around. In a good way, mostly.",
        "You're doing your best. Your best is enough.",
    ],
    "existential": [
        "In the grand void of existence, you're doing remarkably okay.",
        "You're a temporary arrangement of atoms that chose to be productive. Respect.",
        "Time is a flat circle and yet here you are, meeting deadlines.",
        "You exist. Against all odds, you persist. Haunting.",
        "In a simulation or not, your effort is technically real.",
        "You're carbon-based and functional. That's rare.",
        "The universe is expanding and so, somehow, is your to-do list.",
        "Nothing matters and yet you keep showing up. Iconic.",
        "You're brief and significant. Like a good sentence.",
        "Somewhere, a philosopher is writing about someone exactly like you.",
    ],
}

CONTEXT_COMPLIMENTS = {
    "coding": [
        "You type like someone who googles efficiently.",
        "Back on VS Code again? Consistency is your thing.",
        "You debug with the energy of someone who has accepted chaos.",
        "The code compiles. Sometimes. But when it does—chef's kiss.",
        "Stack Overflow is just pair programming with strangers. Smart.",
        "You write code like someone who believes in themselves *enough*.",
        "Fixing bugs you wrote yourself is a humbling superpower.",
    ],
    "late_night": [
        "Still awake? That's… a choice.",
        "The truly dedicated and the deeply unhinged look the same at 2am.",
        "You're either very passionate or avoiding something. Either way, valid.",
        "Late-night you is wild. Respect.",
        "Sleep is optional. You've decided.",
        "Night owls built civilization. Probably.",
    ],
    "morning": [
        "You woke up. That's step one and you nailed it.",
        "Morning productivity is either a gift or a curse. You'll find out.",
        "Up early. That's either discipline or insomnia. Both are valid.",
        "Morning person behavior. Suspicious, but respect.",
    ],
    "browser": [
        "Research is just productive procrastination with tabs.",
        "You have 47 tabs open. You're curious. Or overwhelmed. Both.",
        "Every rabbit hole you fall into has something useful at the bottom.",
        "Multitasking is a myth you perform excellently.",
    ],
    "idle": [
        "Rest is part of the process. Allegedly.",
        "Even computers need a break. You're basically a computer.",
        "The pause is where the ideas come. Probably.",
        "Strategic stillness. That's the play.",
    ],
}


def get_compliment(mode="default", context=None):
    """Get a compliment based on mode and optional context."""
    if context and context in CONTEXT_COMPLIMENTS and random.random() < 0.4:
        pool = CONTEXT_COMPLIMENTS[context]
    else:
        pool = COMPLIMENTS.get(mode, COMPLIMENTS["default"])
    return random.choice(pool)


def get_all_modes():
    return list(COMPLIMENTS.keys())
