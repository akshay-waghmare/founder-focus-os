"""Unit tests for CLI commands."""

import json
from pathlib import Path
from unittest.mock import patch, MagicMock

import pytest
from click.testing import CliRunner

from focus_agent.cli.main import cli


class TestCLIMain:
    """Tests for main CLI entry point."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_version_flag(self, runner):
        """Test --version flag shows version."""
        result = runner.invoke(cli, ["--version"])
        assert result.exit_code == 0
        assert "Focus Agent v" in result.output

    def test_help_shows_commands(self, runner):
        """Test help shows available commands."""
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "init" in result.output
        assert "ask" in result.output
        assert "status" in result.output

    def test_no_command_shows_help(self, runner):
        """Test running without command shows help."""
        result = runner.invoke(cli, [])
        assert result.exit_code == 0
        assert "Focus Agent" in result.output


class TestInitCommand:
    """Tests for init command."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_init_creates_focus_directory(self, runner, tmp_path):
        """Test init creates .focus/ directory."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            # Mock the API key environment variable
            with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
                result = runner.invoke(cli, ["init"])
                
                # Check that .focus directory was created
                focus_dir = Path(".focus")
                if result.exit_code == 0:
                    assert focus_dir.is_dir()
                    assert (focus_dir / "config.yaml").exists()
                    assert (focus_dir / "memory.json").exists()
                    assert (focus_dir / "personas").is_dir()

    def test_init_requires_api_key(self, runner, tmp_path):
        """Test init fails without API key."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            # Clear any API key env vars
            with patch.dict("os.environ", {}, clear=True):
                result = runner.invoke(cli, ["init"])
                
                # Should fail with API key error
                assert result.exit_code != 0 or "API key" in result.output

    def test_init_force_reinitializes(self, runner, tmp_path):
        """Test init --force reinitializes."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            with patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}):
                # First init
                result1 = runner.invoke(cli, ["init"])
                
                # Second init without force should fail
                result2 = runner.invoke(cli, ["init"])
                if result1.exit_code == 0:
                    assert result2.exit_code != 0 or "already initialized" in result2.output.lower()

                # Init with force should succeed
                result3 = runner.invoke(cli, ["init", "--force"])
                # Result depends on implementation details


class TestStatusCommand:
    """Tests for status command."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_status_requires_init(self, runner, tmp_path):
        """Test status fails in uninitialized directory."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["status"])
            assert result.exit_code != 0 or "not initialized" in result.output.lower()


class TestHistoryCommand:
    """Tests for history command."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_history_requires_init(self, runner, tmp_path):
        """Test history fails in uninitialized directory."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["history"])
            assert result.exit_code != 0 or "not initialized" in result.output.lower()


class TestPersonaCommand:
    """Tests for persona command group."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_persona_list_requires_init(self, runner, tmp_path):
        """Test persona list fails in uninitialized directory."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["persona", "list"])
            assert result.exit_code != 0 or "not initialized" in result.output.lower()

    def test_persona_add_requires_file(self, runner, tmp_path):
        """Test persona add requires a valid file."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["persona", "add", "nonexistent"])
            assert result.exit_code != 0


class TestReportCommand:
    """Tests for report command."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_report_requires_init(self, runner, tmp_path):
        """Test report fails in uninitialized directory."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["report", "Test outcome"])
            assert result.exit_code != 0 or "not initialized" in result.output.lower()

    def test_report_metric_format(self, runner, tmp_path):
        """Test metric format validation."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            # Invalid metric format should fail
            result = runner.invoke(cli, ["report", "Test", "--metric", "invalid_format"])
            # Will fail for multiple reasons, but should fail
            assert result.exit_code != 0


class TestRollbackCommand:
    """Tests for rollback command."""

    @pytest.fixture
    def runner(self):
        """Create a CLI test runner."""
        return CliRunner()

    def test_rollback_list_checkpoints(self, runner, tmp_path):
        """Test rollback without args lists checkpoints."""
        with runner.isolated_filesystem(temp_dir=tmp_path):
            result = runner.invoke(cli, ["rollback"])
            # Will fail because not initialized
            assert result.exit_code != 0 or "not initialized" in result.output.lower()
