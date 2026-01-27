"""Constitutional validation for Focus Agent.

Enforces the 5 constitutional principles:
1. Clarity Over Completeness - Max 3 steps, 6-section format, no jargon
2. Bottleneck-First Thinking - Focus on the constraint
3. Strategic Synthesis - Hide framework terminology
4. Time-Bounded Experiments - 2-4 week cycles
5. Ruthless Scope Management - Mandatory ignore lists

This module validates AI outputs against these rules and triggers
regeneration if violations are detected.
"""

import re
from dataclasses import dataclass, field
from typing import Optional

from focus_agent.models.recommendation import Recommendation
from focus_agent.utils.errors import ValidationError


# Framework jargon that should never appear in user-facing output
# These terms indicate framework leakage and violate Principle III
BANNED_TERMS = [
    # Game Theory
    "nash equilibrium",
    "game theory",
    "bayesian",
    "level-k reasoning",
    "dominant strategy",
    "prisoner's dilemma",
    "zero-sum",
    "minimax",
    "subgame perfect",

    # Growth/Marketing Frameworks
    "aarrr",
    "pirate metrics",
    "ice score",
    "ice framework",
    "rice score",
    "rice framework",
    "pareto principle",
    "80/20 rule",
    "power law",

    # StoryBrand
    "storybrand",
    "sb7",
    "sb7 framework",
    "donald miller",

    # General Framework Names
    "framework",
    "methodology",
    "model suggests",
]

# Action verbs that suggest focusing on solutions rather than constraints
SOLUTION_KEYWORDS = [
    "implement", "create", "build", "add", "develop", "make", "write",
    "design", "code", "deploy", "launch"
]

# Words that suggest describing constraints properly
CONSTRAINT_KEYWORDS = [
    "slow", "low", "high", "stuck", "blocked", "limited", "insufficient",
    "missing", "lack", "gap", "bottleneck", "constraint", "drops", "fails"
]


@dataclass
class ValidationResult:
    """Result of constitutional validation.

    Attributes:
        valid: Whether the content passed validation
        errors: List of validation errors
        warnings: List of non-fatal warnings
        correctable: Whether errors can be auto-corrected
    """

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    correctable: bool = True


class ConstitutionalValidator:
    """Validates recommendations against constitutional principles."""

    def __init__(self, strict: bool = True):
        """Initialize validator.

        Args:
            strict: If True, treat warnings as errors
        """
        self.strict = strict

    def validate(self, recommendation: Recommendation) -> ValidationResult:
        """Validate a recommendation against all constitutional principles.

        Args:
            recommendation: The recommendation to validate

        Returns:
            ValidationResult with validation status and any errors/warnings
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Principle I: Clarity Over Completeness
        clarity_result = self._validate_clarity(recommendation)
        errors.extend(clarity_result.errors)
        warnings.extend(clarity_result.warnings)

        # Principle III: Strategic Synthesis (no jargon)
        jargon_result = self._validate_no_jargon(recommendation)
        errors.extend(jargon_result.errors)
        warnings.extend(jargon_result.warnings)

        # Principle IV: Time-Bounded Experiments
        time_result = self._validate_time_bounds(recommendation)
        errors.extend(time_result.errors)
        warnings.extend(time_result.warnings)

        # Principle V: Ruthless Scope Management
        scope_result = self._validate_scope_management(recommendation)
        errors.extend(scope_result.errors)
        warnings.extend(scope_result.warnings)

        # Determine if valid
        if self.strict:
            is_valid = len(errors) == 0 and len(warnings) == 0
        else:
            is_valid = len(errors) == 0

        return ValidationResult(
            valid=is_valid,
            errors=errors,
            warnings=warnings,
            correctable=len(errors) <= 3,  # More than 3 errors = needs regeneration
        )

    def _validate_clarity(self, recommendation: Recommendation) -> ValidationResult:
        """Validate Principle I: Clarity Over Completeness.

        Checks:
        - All 6 sections present
        - Maximum 3 steps in plan
        - Focus is a single clear action
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Check all 6 sections present (Pydantic handles this, but double-check content)
        if not recommendation.bottleneck or len(recommendation.bottleneck.strip()) < 10:
            errors.append("Bottleneck section is missing or too short")

        if not recommendation.focus or len(recommendation.focus.strip()) < 5:
            errors.append("Focus section is missing or too short")

        if not recommendation.why or len(recommendation.why.strip()) < 20:
            errors.append("Why section is missing or too short")

        if not recommendation.direction or len(recommendation.direction.strip()) < 10:
            errors.append("Direction section is missing or too short")

        # Check step count (Pydantic validator should catch this, but verify)
        if len(recommendation.plan.steps) > 3:
            errors.append(
                f"Plan has {len(recommendation.plan.steps)} steps, maximum is 3. "
                "Focus on the essential minimum."
            )

        # Check focus is singular (warn if it contains "and" suggesting multiple actions)
        if " and " in recommendation.focus.lower() and len(recommendation.focus) > 100:
            warnings.append(
                "Focus may contain multiple actions. Consider simplifying to one clear action."
            )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def _validate_no_jargon(self, recommendation: Recommendation) -> ValidationResult:
        """Validate Principle III: Strategic Synthesis (Hidden Frameworks).

        Checks for framework jargon that should not appear in user-facing output.
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Combine all text for jargon check
        full_text = " ".join([
            recommendation.bottleneck,
            recommendation.focus,
            recommendation.why,
            recommendation.direction,
            *recommendation.ignore_list,
            *[step.description for step in recommendation.plan.steps],
        ]).lower()

        # Check for banned terms
        found_terms: list[str] = []
        for term in BANNED_TERMS:
            if term.lower() in full_text:
                found_terms.append(term)

        if found_terms:
            errors.append(
                f"Framework jargon detected: {', '.join(found_terms)}. "
                "Remove framework terminology and use plain language."
            )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def _validate_time_bounds(self, recommendation: Recommendation) -> ValidationResult:
        """Validate Principle IV: Time-Bounded Experiments.

        Checks:
        - Plan duration is 2-4 weeks
        - Each step has a metric and target
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Check duration (Pydantic should catch this, but verify)
        if not (2 <= recommendation.plan.duration_weeks <= 4):
            errors.append(
                f"Plan duration is {recommendation.plan.duration_weeks} weeks, "
                "must be 2-4 weeks for time-bounded experiments."
            )

        # Check each step has metric and target
        for i, step in enumerate(recommendation.plan.steps, 1):
            if not step.metric or len(step.metric.strip()) < 2:
                errors.append(f"Step {i} is missing a metric. Each step needs a measurable outcome.")

            # Check for vague metrics
            vague_metrics = ["research", "explore", "think", "consider", "review"]
            if any(v in step.metric.lower() for v in vague_metrics):
                warnings.append(
                    f"Step {i} metric '{step.metric}' may be too vague. "
                    "Use measurable metrics like 'docs_created', 'tests_passed'."
                )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def _validate_scope_management(self, recommendation: Recommendation) -> ValidationResult:
        """Validate Principle V: Ruthless Scope Management.

        Checks:
        - Ignore list has 3-10 items
        - Ignore list items are specific (not vague)
        """
        errors: list[str] = []
        warnings: list[str] = []

        # Check ignore list count (Pydantic should catch this)
        ignore_count = len(recommendation.ignore_list)
        if ignore_count < 3:
            errors.append(
                f"Ignore list has only {ignore_count} items, minimum is 3. "
                "Explicitly state what NOT to focus on."
            )
        elif ignore_count > 10:
            warnings.append(
                f"Ignore list has {ignore_count} items. Consider being more selective (max 10)."
            )

        # Check for vague ignore items
        vague_phrases = ["other things", "everything else", "etc", "and more", "various"]
        for item in recommendation.ignore_list:
            item_lower = item.lower()
            if any(v in item_lower for v in vague_phrases):
                warnings.append(
                    f"Ignore list item '{item[:50]}...' is too vague. Be specific."
                )
            if len(item) < 10:
                warnings.append(
                    f"Ignore list item '{item}' is too short. Provide context for why to ignore."
                )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)

    def validate_bottleneck_description(self, description: str) -> ValidationResult:
        """Validate a bottleneck description.

        Checks that it's stated as a constraint, not a solution.

        Args:
            description: Bottleneck description to validate

        Returns:
            ValidationResult
        """
        errors: list[str] = []
        warnings: list[str] = []

        description_lower = description.lower()

        # Check if it starts with a solution keyword
        first_word = description.split()[0].lower() if description.split() else ""
        if first_word in SOLUTION_KEYWORDS:
            warnings.append(
                f"Bottleneck starts with '{first_word}', which suggests a solution. "
                "State the constraint instead (e.g., 'slow API response' not 'optimize the API')."
            )

        # Check if it contains constraint keywords (good sign)
        has_constraint_word = any(kw in description_lower for kw in CONSTRAINT_KEYWORDS)
        if not has_constraint_word and len(description) > 50:
            warnings.append(
                "Bottleneck description may not clearly state a constraint. "
                "Consider rephrasing to emphasize what's blocking progress."
            )

        return ValidationResult(valid=len(errors) == 0, errors=errors, warnings=warnings)


def validate_recommendation(
    recommendation: Recommendation,
    strict: bool = True
) -> ValidationResult:
    """Convenience function to validate a recommendation.

    Args:
        recommendation: Recommendation to validate
        strict: Whether to treat warnings as errors

    Returns:
        ValidationResult
    """
    validator = ConstitutionalValidator(strict=strict)
    return validator.validate(recommendation)


def check_for_jargon(text: str) -> list[str]:
    """Check text for framework jargon.

    Args:
        text: Text to check

    Returns:
        List of found jargon terms
    """
    text_lower = text.lower()
    return [term for term in BANNED_TERMS if term.lower() in text_lower]
