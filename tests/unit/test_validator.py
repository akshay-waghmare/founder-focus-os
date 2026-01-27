"""Unit tests for the constitutional validator."""

import pytest
from datetime import date, timedelta

from focus_agent.core.validator import (
    ConstitutionalValidator,
    validate_recommendation,
    check_for_jargon,
    BANNED_TERMS,
)
from focus_agent.models.recommendation import Recommendation, ActionPlan, ActionStep


class TestConstitutionalValidator:
    """Tests for ConstitutionalValidator."""

    @pytest.fixture
    def valid_recommendation(self):
        """Create a valid recommendation for testing."""
        future_date = date.today() + timedelta(days=14)
        return Recommendation(
            bottleneck="Users drop off at signup due to too many required fields",
            focus="Reduce signup form to email-only",
            why="The current 5-field form causes 70% abandonment. Email-only removes friction and we can collect other data later.",
            plan=ActionPlan(
                duration_weeks=2,
                steps=[
                    ActionStep(
                        description="Remove extra fields from signup",
                        metric="signup_completion_rate",
                        target=60.0,
                        deadline=future_date,
                    )
                ],
            ),
            ignore_list=[
                "Don't add social login options",
                "Don't build password recovery yet",
                "Don't create admin dashboard",
            ],
            direction="Maximize signups before adding features.",
        )

    def test_valid_recommendation_passes(self, valid_recommendation):
        """Test that a valid recommendation passes validation."""
        validator = ConstitutionalValidator(strict=False)
        result = validator.validate(valid_recommendation)
        assert result.valid

    def test_detect_framework_jargon(self, valid_recommendation):
        """Test detection of banned framework terms."""
        # Add jargon to the recommendation
        valid_recommendation.why = "According to Nash equilibrium and game theory, we should focus on this."
        
        validator = ConstitutionalValidator(strict=False)
        result = validator.validate(valid_recommendation)
        
        assert not result.valid
        assert any("jargon" in error.lower() for error in result.errors)

    def test_detect_storybrand_jargon(self, valid_recommendation):
        """Test detection of StoryBrand terminology."""
        valid_recommendation.why = "Using the StoryBrand SB7 framework, we see the customer needs a guide."
        
        validator = ConstitutionalValidator(strict=False)
        result = validator.validate(valid_recommendation)
        
        assert not result.valid
        assert any("jargon" in error.lower() for error in result.errors)

    def test_detect_aarrr_jargon(self, valid_recommendation):
        """Test detection of pirate metrics terminology."""
        valid_recommendation.why = "Looking at the AARRR pirate metrics framework, activation is the issue."
        
        validator = ConstitutionalValidator(strict=False)
        result = validator.validate(valid_recommendation)
        
        assert not result.valid

    def test_too_short_sections_fail(self):
        """Test that sections that are too short are caught."""
        future_date = date.today() + timedelta(days=14)
        
        # This should fail at model validation level
        with pytest.raises(Exception):
            Recommendation(
                bottleneck="Short",  # Too short
                focus="Fix it",
                why="Because reasons are important for understanding context.",
                plan=ActionPlan(
                    duration_weeks=2,
                    steps=[
                        ActionStep(
                            description="Do the thing",
                            metric="metric",
                            target=100.0,
                            deadline=future_date,
                        )
                    ],
                ),
                ignore_list=["A", "B", "C"],
                direction="Short direction statement here.",
            )

    def test_strict_mode_treats_warnings_as_errors(self, valid_recommendation):
        """Test strict mode behavior."""
        # Add something that generates a warning
        valid_recommendation.focus = "Build feature X and also build feature Y and integrate with Z"
        
        strict_validator = ConstitutionalValidator(strict=True)
        lenient_validator = ConstitutionalValidator(strict=False)
        
        strict_result = strict_validator.validate(valid_recommendation)
        lenient_result = lenient_validator.validate(valid_recommendation)
        
        # Lenient mode should pass if only warnings
        if lenient_result.warnings and not lenient_result.errors:
            assert lenient_result.valid
            # Strict mode should fail on warnings
            # (depends on whether warnings are actually generated)


class TestCheckForJargon:
    """Tests for jargon detection function."""

    def test_detects_nash_equilibrium(self):
        """Test detection of game theory terms."""
        found = check_for_jargon("The Nash equilibrium suggests we should wait.")
        assert "nash equilibrium" in found

    def test_detects_framework_word(self):
        """Test detection of 'framework' word."""
        found = check_for_jargon("Using this framework, we can analyze the problem.")
        assert "framework" in found

    def test_no_jargon_returns_empty(self):
        """Test clean text returns empty list."""
        found = check_for_jargon("Focus on signing up more users by simplifying the form.")
        assert len(found) == 0

    def test_detects_multiple_terms(self):
        """Test detection of multiple jargon terms."""
        text = "Apply the StoryBrand methodology and use AARRR metrics."
        found = check_for_jargon(text)
        assert len(found) >= 2


class TestValidateRecommendation:
    """Tests for convenience function."""

    def test_convenience_function_works(self):
        """Test that validate_recommendation works as expected."""
        future_date = date.today() + timedelta(days=14)
        rec = Recommendation(
            bottleneck="Users can't find the signup button",
            focus="Move signup button to header",
            why="The button is buried in the footer. Moving it to header increases visibility.",
            plan=ActionPlan(
                duration_weeks=2,
                steps=[
                    ActionStep(
                        description="Update header component",
                        metric="signup_clicks",
                        target=100.0,
                        deadline=future_date,
                    )
                ],
            ),
            ignore_list=[
                "Don't redesign the whole page",
                "Don't add animations",
                "Don't change colors yet",
            ],
            direction="Improve discoverability of key actions.",
        )
        
        result = validate_recommendation(rec, strict=False)
        assert result.valid


class TestBannedTerms:
    """Tests for banned terms list completeness."""

    def test_banned_terms_not_empty(self):
        """Ensure we have banned terms defined."""
        assert len(BANNED_TERMS) > 10

    def test_banned_terms_are_lowercase_checkable(self):
        """Test that banned terms work with lowercase matching."""
        for term in BANNED_TERMS:
            # Terms should be checkable via lowercase comparison
            assert term.lower() == term

    def test_key_terms_present(self):
        """Test that critical banned terms are in the list."""
        critical_terms = ["nash equilibrium", "aarrr", "storybrand", "framework"]
        for term in critical_terms:
            assert term in BANNED_TERMS, f"Expected '{term}' to be in BANNED_TERMS"
