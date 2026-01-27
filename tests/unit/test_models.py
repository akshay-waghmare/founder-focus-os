"""Unit tests for Focus Agent data models."""

from datetime import date, datetime, timedelta

import pytest
from pydantic import ValidationError

from focus_agent.models import (
    ProjectContext,
    ProjectType,
    Bottleneck,
    BottleneckStatus,
    MetricTracker,
    DataPoint,
    Recommendation,
    ActionPlan,
    ActionStep,
    Persona,
    PersonaType,
    PersonaPriority,
    Interaction,
    InteractionOutcome,
    ConversationMemory,
)


class TestProjectContext:
    """Tests for ProjectContext model."""

    def test_create_basic_project(self):
        """Test creating a basic project context."""
        project = ProjectContext(
            name="Test Project",
            type=ProjectType.SOFTWARE,
        )
        assert project.name == "Test Project"
        assert project.type == ProjectType.SOFTWARE
        assert project.goals == []

    def test_project_with_all_fields(self):
        """Test project with all fields populated."""
        project = ProjectContext(
            name="Full Project",
            type=ProjectType.BUSINESS,
            description="A complete project",
            goals=["Goal 1", "Goal 2"],
        )
        assert project.description == "A complete project"
        assert len(project.goals) == 2

    def test_project_type_enum(self):
        """Test all project type values work."""
        for ptype in ["software", "business", "learning", "personal"]:
            project = ProjectContext(name="Test", type=ProjectType(ptype))
            assert project.type.value == ptype


class TestBottleneck:
    """Tests for Bottleneck model."""

    def test_create_bottleneck(self):
        """Test creating a basic bottleneck."""
        bottleneck = Bottleneck(description="Users can't sign up")
        assert bottleneck.description == "Users can't sign up"
        assert bottleneck.status == BottleneckStatus.ACTIVE

    def test_resolve_bottleneck(self):
        """Test resolving a bottleneck."""
        bottleneck = Bottleneck(description="Slow page load")
        bottleneck.resolve()
        assert bottleneck.status == BottleneckStatus.RESOLVED

    def test_validate_bottleneck_method(self):
        """Test validating a bottleneck updates timestamp."""
        bottleneck = Bottleneck(description="Missing feature")
        initial_time = bottleneck.last_validated_at
        bottleneck.validate_bottleneck()  # Use the correct method name
        assert bottleneck.last_validated_at >= initial_time


class TestMetricTracker:
    """Tests for MetricTracker model."""

    def test_create_metric(self):
        """Test creating a metric tracker."""
        metric = MetricTracker(
            name="conversion_rate",
            unit="percentage",
            target=50.0,
            current=30.0,
        )
        assert metric.name == "conversion_rate"
        assert len(metric.history) == 0

    def test_add_value(self):
        """Test adding values to a metric."""
        metric = MetricTracker(
            name="signup_rate",
            unit="percentage",
            target=60.0,
            current=25.0,
        )
        metric.add_measurement(30.0)
        assert metric.current == 30.0
        assert len(metric.history) == 1

    def test_trend_detection(self):
        """Test trend calculation."""
        metric = MetricTracker(
            name="users",
            unit="count",
            target=1000.0,
            current=0.0,
        )
        for i in range(5):
            metric.add_measurement(float(i * 10))
        # Metric should have history now
        assert len(metric.history) == 5


class TestActionStep:
    """Tests for ActionStep model."""

    def test_create_step(self):
        """Test creating an action step."""
        step = ActionStep(
            description="Ship the signup flow",
            metric="signup_rate",
            target=60.0,
            deadline=date.today() + timedelta(days=7),
        )
        assert step.description == "Ship the signup flow"
        assert step.target == 60.0

    def test_step_description_min_length(self):
        """Test step description minimum length validation."""
        with pytest.raises(ValidationError):
            ActionStep(
                description="Go",  # Too short
                metric="test",
                target=10.0,
                deadline=date.today() + timedelta(days=7),
            )


class TestActionPlan:
    """Tests for ActionPlan model - constitutional constraints."""

    def test_max_three_steps_enforced(self):
        """Test constitutional constraint: max 3 steps."""
        future_date = date.today() + timedelta(days=14)
        
        # This should fail - description needs at least 5 chars
        with pytest.raises(ValidationError) as exc_info:
            ActionPlan(
                duration_weeks=2,
                steps=[
                    ActionStep(description=f"Step number {i} action", metric="test", target=1.0, deadline=future_date)
                    for i in range(4)
                ],
            )
        # Check for the error - either validation error or custom message
        error_str = str(exc_info.value).lower()
        assert "max" in error_str or "3" in error_str or "step" in error_str

    def test_valid_plan_with_three_steps(self):
        """Test that exactly 3 steps is valid."""
        future_date = date.today() + timedelta(days=14)
        plan = ActionPlan(
            duration_weeks=2,
            steps=[
                ActionStep(description=f"Step {i} description", metric="test", target=1.0, deadline=future_date)
                for i in range(3)
            ],
        )
        assert len(plan.steps) == 3

    def test_duration_must_be_2_to_4_weeks(self):
        """Test duration constraint."""
        future_date = date.today() + timedelta(days=14)
        
        # 1 week should fail
        with pytest.raises(ValidationError):
            ActionPlan(
                duration_weeks=1,
                steps=[ActionStep(description="Do something", metric="test", target=1.0, deadline=future_date)],
            )

        # 5 weeks should fail
        with pytest.raises(ValidationError):
            ActionPlan(
                duration_weeks=5,
                steps=[ActionStep(description="Do something", metric="test", target=1.0, deadline=future_date)],
            )


class TestRecommendation:
    """Tests for Recommendation model - constitutional constraints."""

    @pytest.fixture
    def valid_recommendation_data(self):
        """Provide valid recommendation data."""
        future_date = date.today() + timedelta(days=14)
        return {
            "bottleneck": "Users can't complete the signup flow",
            "focus": "Ship a simplified email-only signup",
            "why": "The current signup has too many steps causing 70% drop-off. Simplifying to email-only removes friction.",
            "plan": ActionPlan(
                duration_weeks=2,
                steps=[
                    ActionStep(
                        description="Build email signup endpoint",
                        metric="endpoint_response_time",
                        target=100.0,
                        deadline=future_date,
                    )
                ],
            ),
            "ignore_list": [
                "Don't add social login",
                "Don't build SSO integration",
                "Don't optimize the existing flow",
            ],
            "direction": "Reduce friction to grow user base before adding features.",
        }

    def test_ignore_list_minimum_three(self, valid_recommendation_data):
        """Test constitutional constraint: min 3 ignore items."""
        valid_recommendation_data["ignore_list"] = ["Item 1", "Item 2"]  # Only 2
        
        with pytest.raises(ValidationError) as exc_info:
            Recommendation(**valid_recommendation_data)
        assert "at least 3" in str(exc_info.value).lower() or "min_length" in str(exc_info.value).lower()

    def test_ignore_list_maximum_ten(self, valid_recommendation_data):
        """Test constitutional constraint: max 10 ignore items."""
        valid_recommendation_data["ignore_list"] = [f"Ignore item {i}" for i in range(11)]
        
        with pytest.raises(ValidationError) as exc_info:
            Recommendation(**valid_recommendation_data)
        assert "10" in str(exc_info.value) or "max_length" in str(exc_info.value).lower()

    def test_valid_recommendation_all_sections(self, valid_recommendation_data):
        """Test that a valid recommendation passes all checks."""
        rec = Recommendation(**valid_recommendation_data)
        assert rec.bottleneck
        assert rec.focus
        assert rec.why
        assert rec.plan
        assert len(rec.ignore_list) >= 3
        assert rec.direction

    def test_to_display_text(self, valid_recommendation_data):
        """Test recommendation formatting."""
        rec = Recommendation(**valid_recommendation_data)
        text = rec.to_display_text()
        assert "## Current Bottleneck" in text
        assert "## Recommended Focus" in text
        assert "## Ignore List" in text


class TestPersona:
    """Tests for Persona model."""

    def test_create_persona(self):
        """Test creating a persona."""
        persona = Persona(
            name="Test Advisor",
            type=PersonaType.CUSTOM,
            expertise=["testing", "quality"],
            activation_keywords=["test", "qa", "quality"],
            prompt_template="You are a testing expert who helps with quality assurance and test automation.",
        )
        assert persona.name == "Test Advisor"
        assert persona.type == PersonaType.CUSTOM

    def test_matches_question_positive(self):
        """Test positive keyword matching."""
        persona = Persona(
            name="Growth Expert",
            type=PersonaType.BUILTIN,
            expertise=["growth", "metrics", "acquisition"],
            activation_keywords=["growth", "users", "conversion"],
            prompt_template="You are a growth expert who helps companies scale their user acquisition and optimize metrics.",
        )
        score = persona.matches_question("How do I increase user growth?")
        assert score > 0.3  # Should match "growth" and "user"

    def test_matches_question_negative(self):
        """Test low score for irrelevant question."""
        persona = Persona(
            name="Legal Advisor",
            type=PersonaType.CUSTOM,
            expertise=["legal", "contracts", "compliance"],
            activation_keywords=["legal", "contract", "compliance"],
            prompt_template="You are a legal expert who helps with contracts and regulatory compliance matters.",
        )
        score = persona.matches_question("How do I build a landing page?")
        assert score < 0.2  # Should not match


class TestInteraction:
    """Tests for Interaction model."""

    @pytest.fixture
    def valid_interaction_data(self):
        """Provide valid interaction data."""
        future_date = date.today() + timedelta(days=14)
        return {
            "id": "test-123",
            "user_question": "What should I work on today?",
            "bottleneck": Bottleneck(description="No clear priority"),
            "recommendation": Recommendation(
                bottleneck="No clear priority for the week",
                focus="Define top 3 priorities",
                why="Without priorities, effort is scattered. Focus brings results.",
                plan=ActionPlan(
                    duration_weeks=2,
                    steps=[
                        ActionStep(
                            description="Write priority list",
                            metric="priorities_defined",
                            target=3.0,
                            deadline=future_date,
                        )
                    ],
                ),
                ignore_list=[
                    "Don't check email first thing",
                    "Don't start meetings before priorities",
                    "Don't add new tasks until current ones done",
                ],
                direction="Become focused before becoming busy.",
            ),
        }

    def test_create_interaction(self, valid_interaction_data):
        """Test creating an interaction."""
        interaction = Interaction(**valid_interaction_data)
        assert interaction.id == "test-123"
        assert interaction.outcome is None

    def test_add_outcome(self, valid_interaction_data):
        """Test adding an outcome to interaction."""
        interaction = Interaction(**valid_interaction_data)
        outcome = InteractionOutcome(
            summary="Defined priorities, felt more focused",
            bottleneck_resolved=True,
        )
        interaction.add_outcome(outcome)
        assert interaction.outcome is not None
        assert interaction.outcome.bottleneck_resolved is True


class TestConversationMemory:
    """Tests for ConversationMemory model."""

    def test_create_empty_memory(self):
        """Test creating empty memory."""
        memory = ConversationMemory()
        assert memory.total_count == 0
        assert len(memory.interactions) == 0

    def test_add_interaction(self):
        """Test adding interactions to memory."""
        # Create valid_interaction_data inline for this test
        future_date = date.today() + timedelta(days=14)
        interaction = Interaction(
            id="test-456",
            user_question="Test question",
            bottleneck=Bottleneck(description="Test bottleneck"),
            recommendation=Recommendation(
                bottleneck="Test bottleneck description",
                focus="Test focus action",
                why="Test reasoning for the recommendation.",
                plan=ActionPlan(
                    duration_weeks=2,
                    steps=[
                        ActionStep(
                            description="Test step one",
                            metric="test_metric",
                            target=100.0,
                            deadline=future_date,
                        )
                    ],
                ),
                ignore_list=["Don't do this", "Don't do that", "Ignore this too"],
                direction="Test direction compass.",
            ),
        )
        
        memory = ConversationMemory()
        memory.add_interaction(interaction)
        assert memory.total_count == 1
        assert len(memory.interactions) == 1

    def test_needs_archiving(self):
        """Test archive threshold detection."""
        memory = ConversationMemory()
        memory.archive_threshold = 10  # Set threshold after creation
        assert not memory.needs_archiving()
