"""Tests for UI module."""

import os
import sys
import json
from unittest.mock import patch, MagicMock
from io import StringIO

import pytest

from pathmanager.ui import (
    UI,
    ColorConfig,
    detect_color_support,
    get_ui,
    set_ui,
    AURORA_THEME,
)


class TestColorConfig:
    def test_default_config(self):
        config = ColorConfig()
        assert config.enabled is True
        assert config.force is False

    def test_custom_config(self):
        config = ColorConfig(enabled=False, force=True)
        assert config.enabled is False
        assert config.force is True


class TestDetectColorSupport:
    def test_force_color_true(self):
        config = ColorConfig(enabled=True, force=True)
        assert detect_color_support(config) is True

    def test_force_color_false(self):
        config = ColorConfig(enabled=False, force=False)
        assert detect_color_support(config) is False

    def test_no_color_env(self):
        config = ColorConfig(enabled=True, force=False)
        with patch.dict(os.environ, {"NO_COLOR": "1"}, clear=False):
            assert detect_color_support(config) is False

    def test_force_color_env(self):
        # FORCE_COLOR wins when no explicit --color flag (enabled=True, force=False)
        config = ColorConfig(enabled=True, force=False)
        with patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=False):
            assert detect_color_support(config) is True

        # But --color=never (enabled=False) wins over FORCE_COLOR
        config = ColorConfig(enabled=False, force=False)
        with patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=False):
            assert detect_color_support(config) is False

    def test_term_dumb(self):
        config = ColorConfig(enabled=True, force=False)
        with patch.dict(os.environ, {"TERM": "dumb"}, clear=False):
            assert detect_color_support(config) is False

    def test_priority_order(self):
        # --color=always (force=True) should win over NO_COLOR
        config = ColorConfig(enabled=True, force=True)
        with patch.dict(os.environ, {"NO_COLOR": "1"}, clear=False):
            assert detect_color_support(config) is True

        # --color=never (enabled=False) should win over FORCE_COLOR
        config = ColorConfig(enabled=False, force=False)
        with patch.dict(os.environ, {"FORCE_COLOR": "1"}, clear=False):
            assert detect_color_support(config) is False


class TestUI:
    @pytest.fixture
    def ui(self):
        return UI(color=True, force_color=True)

    @pytest.fixture
    def ui_no_color(self):
        return UI(color=False, force_color=False)

    def test_init_with_color(self):
        ui = UI(color=True, force_color=True)
        assert ui._use_color is True

    def test_init_without_color(self):
        ui = UI(color=False, force_color=False)
        assert ui._use_color is False

    def test_console_properties(self, ui):
        assert ui.console is not None
        assert ui.stderr_console is not None

    def test_print_json(self, ui):
        with patch.object(ui._console, 'print') as mock_print:
            ui.print_json({"key": "value"})
            mock_print.assert_called_once()

    def test_print_banner(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_banner("Test", "Subtitle")
            mock_print.assert_called_once()

    def test_print_info(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_info("Test info")
            mock_print.assert_called_once()

    def test_print_success(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_success("Test success")
            mock_print.assert_called_once()

    def test_print_warning(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_warning("Test warning")
            mock_print.assert_called_once()

    def test_print_error(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_error("Test error")
            mock_print.assert_called_once()

    def test_print_path_list_with_color(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_path_list("user", ["C:\\Path1", "C:\\Path2"])
            assert mock_print.call_count >= 2

    def test_print_path_list_without_color(self, ui_no_color):
        with patch.object(ui_no_color._stderr_console, 'print') as mock_print:
            ui_no_color.print_path_list("user", ["C:\\Path1", "C:\\Path2"])
            assert mock_print.call_count >= 2

    def test_print_path_list_empty(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_path_list("user", [])
            mock_print.assert_called_once()

    def test_print_check_result(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            result = ui.print_check_result("user", ["C:\\Path1", "C:\\Path2"])
            assert isinstance(result, int)
            assert mock_print.call_count >= 2

    def test_print_duplicates_empty(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            result = ui.print_duplicates("user", {})
            assert result == 0
            mock_print.assert_called_once()

    def test_print_duplicates_with_data(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            result = ui.print_duplicates("user", {"c:\\path": [0, 1]})
            assert result == 1
            assert mock_print.call_count >= 3

    def test_print_env_list(self, ui):
        with patch.object(ui._stderr_console, 'print') as mock_print:
            ui.print_env_list("user", {"VAR1": "value1", "VAR2": "value2"})
            assert mock_print.call_count >= 2

    def test_confirm(self, ui):
        with patch('pathmanager.ui.Confirm.ask', return_value=True) as mock_ask:
            result = ui.confirm("Test?", default=False)
            assert result is True
            mock_ask.assert_called_once()

    def test_progress_context(self, ui):
        progress = ui.progress_context()
        assert progress is not None


class TestGlobalUI:
    def test_get_ui_singleton(self):
        set_ui(None)  # Reset
        ui1 = get_ui()
        ui2 = get_ui()
        assert ui1 is ui2

    def test_set_ui(self):
        custom_ui = UI(color=False, force_color=False)
        set_ui(custom_ui)
        assert get_ui() is custom_ui


class TestAuroraTheme:
    def test_theme_exists(self):
        assert AURORA_THEME is not None
        assert "success" in AURORA_THEME.styles
        assert "error" in AURORA_THEME.styles
        assert "warning" in AURORA_THEME.styles
        assert "info" in AURORA_THEME.styles


class TestCLIColorFlags:
    """Test CLI integration with color flags."""

    def test_json_output_separation(self):
        """Verify JSON goes to stdout, visual to stderr."""
        from pathmanager.cli import main
        import sys

        # Capture stdout and stderr
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = StringIO()
        sys.stderr = StringIO()

        try:
            # Run with --json
            sys.argv = ["pathmanager", "--json", "--no-banner", "list", "--scope", "user"]
            main()
            stdout_output = sys.stdout.getvalue()
            stderr_output = sys.stderr.getvalue()

            # JSON should be valid and on stdout
            data = json.loads(stdout_output.strip())
            assert "scope" in data
            assert "paths" in data

            # No visual output on stderr for JSON mode
            assert "PATH entries" not in stderr_output
        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

    def test_no_banner_flag(self):
        """Test --no-banner suppresses banner."""
        from pathmanager.cli import main
        import sys

        old_stderr = sys.stderr
        sys.stderr = StringIO()

        try:
            sys.argv = ["pathmanager", "--no-banner", "list", "--scope", "user"]
            main()
            stderr_output = sys.stderr.getvalue()
            # Should not contain banner box
            assert "PathManager" not in stderr_output or "┌" not in stderr_output
        finally:
            sys.stderr = old_stderr

    def test_color_never_flag(self):
        """Test --color never disables colors."""
        from pathmanager.cli import main
        from pathmanager.ui import detect_color_support
        from pathmanager.ui import ColorConfig

        config = ColorConfig(enabled=False, force=False)
        assert detect_color_support(config) is False


if __name__ == "__main__":
    pytest.main([__file__, "-v"])