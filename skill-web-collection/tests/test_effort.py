import unittest
import os
import sys
import subprocess
import importlib.util

script_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../scripts/agy-collect-wrapper.py"))
spec = importlib.util.spec_from_file_location("agy_collect_wrapper", script_path)
agy_collect_wrapper = importlib.util.module_from_spec(spec)
sys.modules["agy_collect_wrapper"] = agy_collect_wrapper
spec.loader.exec_module(agy_collect_wrapper)

from agy_collect_wrapper import run_agy_session

class TestAgyEffortHandling(unittest.TestCase):
    def test_run_agy_session_effort_empty(self):
        # Mock subprocess.run to inspect command arguments when effort is empty
        original_run = subprocess.run
        captured_cmd = []

        class MockCompletedProcess:
            returncode = 0
            stdout = '{"response": "ok"}'
            stderr = ''

        def mock_run(cmd, **kwargs):
            captured_cmd.extend(cmd)
            return MockCompletedProcess()

        subprocess.run = mock_run
        try:
            status, content, usage = run_agy_session("test prompt", "gemini-4-hydrogen-low", "")
            self.assertEqual(status, "OK")
            self.assertIn("agy", captured_cmd)
            self.assertIn("--model", captured_cmd)
            self.assertIn("gemini-4-hydrogen-low", captured_cmd)
            self.assertNotIn("--effort", captured_cmd)
        finally:
            subprocess.run = original_run

    def test_run_agy_session_effort_provided(self):
        original_run = subprocess.run
        captured_cmd = []

        class MockCompletedProcess:
            returncode = 0
            stdout = '{"response": "ok"}'
            stderr = ''

        def mock_run(cmd, **kwargs):
            captured_cmd.extend(cmd)
            return MockCompletedProcess()

        subprocess.run = mock_run
        try:
            status, content, usage = run_agy_session("test prompt", "gemini-3.8-flash-low", "low")
            self.assertEqual(status, "OK")
            self.assertIn("agy", captured_cmd)
            self.assertIn("--model", captured_cmd)
            self.assertIn("gemini-3.8-flash-low", captured_cmd)
            self.assertIn("--effort", captured_cmd)
            self.assertIn("low", captured_cmd)
        finally:
            subprocess.run = original_run

    def test_run_agy_session_stderr_logging_on_failure(self):
        original_run = subprocess.run
        captured_stderr = []

        class MockCompletedProcess:
            returncode = 1
            stdout = ''
            stderr = 'Error: resource exhausted or rate limit hit'

        def mock_run(cmd, **kwargs):
            return MockCompletedProcess()

        subprocess.run = mock_run
        
        # Capture stderr output
        old_stderr = sys.stderr
        import io
        err_capture = io.StringIO()
        sys.stderr = err_capture

        try:
            status, content, usage = run_agy_session("test prompt", "gemini-4-hydrogen-low", "")
            self.assertEqual(status, "RATE_LIMITED")
            sys.stderr = old_stderr
            log_output = err_capture.getvalue()
            self.assertIn("[agy] session failed with return code 1", log_output)
            self.assertIn("resource exhausted", log_output)
        finally:
            subprocess.run = original_run
            sys.stderr = old_stderr

if __name__ == "__main__":
    unittest.main()
