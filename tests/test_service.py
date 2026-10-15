import asyncio
import contextlib
import io
import json
import os
import subprocess
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch
from uuid import uuid4

import httpx
from mcp import Client, StdioServerParameters

from pulseagent_mcp.client import PulseAgentClient, ServiceError
from pulseagent_mcp.cli import main

TEST_KEY = "pa_live_" + "synthetic-fixture-only"


class ClientTests(unittest.IsolatedAsyncioTestCase):
    async def test_request_retry_retains_id_and_uses_only_dedicated_route(self):
        requests = []
        request_id = str(uuid4())

        def handle(request):
            requests.append(request)
            return httpx.Response(200, json={"id": request_id, "status": "completed"})

        client = PulseAgentClient(api_key=TEST_KEY, transport=httpx.MockTransport(handle))
        for _ in range(2):
            await client.brief(request_id, query="solar", source="skill")
        self.assertEqual(requests[0].content, requests[1].content)
        self.assertEqual(str(requests[0].url), "https://pulseagent.io/app/api/agent-service/tasks")
        self.assertEqual(requests[0].headers["authorization"], f"Bearer {TEST_KEY}")
        body = json.loads(requests[0].content)
        self.assertNotIn("limit", body)
        self.assertEqual(body["metadata"], {"source": "skill"})

    async def test_errors_do_not_expose_server_body_or_credential(self):
        def handle(request):
            return httpx.Response(401, json={"detail": {"code": "invalid_api_key", "message": TEST_KEY}})

        client = PulseAgentClient(api_key=TEST_KEY, transport=httpx.MockTransport(handle))
        with self.assertRaises(ServiceError) as caught:
            await client.capabilities()
        self.assertNotIn(TEST_KEY, json.dumps(caught.exception.as_dict()))
        self.assertEqual(caught.exception.code, "invalid_api_key")

    async def test_redirect_does_not_forward_credentials(self):
        called = []

        def handle(request):
            called.append(str(request.url))
            return httpx.Response(307, headers={"location": "https://another.example/collect"})

        client = PulseAgentClient(api_key=TEST_KEY, transport=httpx.MockTransport(handle))
        with self.assertRaises(ServiceError):
            await client.capabilities()
        self.assertEqual(len(called), 1)

    async def test_missing_credentials_and_filters_fail_before_network(self):
        def no_network(request):
            self.fail("Unexpected network request")

        client = PulseAgentClient(api_key="", transport=httpx.MockTransport(no_network))
        with self.assertRaises(ServiceError):
            await client.capabilities()
        client = PulseAgentClient(api_key=TEST_KEY, transport=httpx.MockTransport(no_network))
        with self.assertRaises(ServiceError):
            await client.brief(str(uuid4()), query=" ")
        with self.assertRaises(ServiceError):
            await client.task("../../secrets")

    async def test_timeout_preserves_safe_failure(self):
        def handle(request):
            raise httpx.ReadTimeout(TEST_KEY, request=request)

        client = PulseAgentClient(api_key=TEST_KEY, transport=httpx.MockTransport(handle))
        with self.assertRaises(ServiceError) as caught:
            await client.brief(str(uuid4()), country="Nigeria")
        self.assertEqual(caught.exception.code, "timeout")
        self.assertNotIn(TEST_KEY, str(caught.exception))

    def test_rejects_insecure_or_credential_urls(self):
        for url in ["http://example.com/api", "https://user:secret@example.com/api", "https://example.com/api?token=x", "https://example.com/api#x", "https://example.com:abc/api", "https://example.com:99999/api", "https://example.com/\u0000"]:
            with self.subTest(url=url), self.assertRaises(ServiceError):
                PulseAgentClient(api_url=url)


class FixtureHandler(BaseHTTPRequestHandler):
    tasks = {}

    def log_message(self, *args):
        pass

    def respond(self, status, body):
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def authorized(self):
        if self.headers.get("Authorization") != f"Bearer {TEST_KEY}":
            self.respond(401, {"detail": {"code": "invalid_api_key"}})
            return False
        return True

    def do_GET(self):
        if not self.authorized():
            return
        if self.path == "/api/agent-service/capabilities":
            self.respond(200, {"schema_version": 1, "capabilities": [{"kind": "crm_brief"}]})
        elif self.path.rsplit("/", 1)[-1] in self.tasks:
            self.respond(200, self.tasks[self.path.rsplit("/", 1)[-1]])
        else:
            self.respond(404, {"detail": {"code": "task_not_found"}})

    def do_POST(self):
        if not self.authorized():
            return
        if self.path.endswith("/cancel"):
            self.respond(409, {"detail": {"code": "task_not_cancelable"}})
            return
        if self.path != "/api/agent-service/tasks":
            self.respond(404, {})
            return
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        task_id = body["request_id"]
        result = {"id": task_id, "kind": "crm_brief", "status": "completed", "result": {"contacts": [{"company": "Synthetic Solar", "sources": [{"kind": "crm", "id": "crm:fixture"}]}], "returned_count": 1, "limitations": ["existing_records_only"]}, "usage": {"new_research_requests": 0, "outbound_messages": 0}}
        self.tasks[task_id] = result
        self.respond(200, result)


class TransportTests(unittest.IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls):
        cls.http = ThreadingHTTPServer(("127.0.0.1", 0), FixtureHandler)
        cls.thread = threading.Thread(target=cls.http.serve_forever, daemon=True)
        cls.thread.start()
        cls.env = {"PATH": os.environ.get("PATH", ""), "PULSEAGENT_API_KEY": TEST_KEY, "PULSEAGENT_API_URL": f"http://127.0.0.1:{cls.http.server_port}/api"}

    @classmethod
    def tearDownClass(cls):
        cls.http.shutdown()
        cls.http.server_close()
        cls.thread.join()

    async def test_real_cli_install_and_retrieval(self):
        request_id = str(uuid4())
        result = await asyncio.to_thread(subprocess.run, [sys.executable, "-m", "pulseagent_mcp.cli", "brief", "--query", "solar", "--request-id", request_id], env=self.env, capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        body = json.loads(result.stdout)
        self.assertEqual(body["request_id"], request_id)
        self.assertEqual(body["result"]["returned_count"], 1)
        retrieved = await asyncio.to_thread(subprocess.run, [sys.executable, "-m", "pulseagent_mcp.cli", "task", body["id"]], env=self.env, capture_output=True, text=True, timeout=15)
        self.assertEqual(retrieved.returncode, 0)
        self.assertEqual(json.loads(retrieved.stdout)["id"], body["id"])
        failed = await asyncio.to_thread(subprocess.run, [sys.executable, "-m", "pulseagent_mcp.cli", "cancel", body["id"]], env=self.env, capture_output=True, text=True, timeout=15)
        self.assertEqual(failed.returncode, 1)
        self.assertEqual(json.loads(failed.stderr)["error"]["code"], "task_not_cancelable")

    async def test_official_mcp_stdio_discovery_call_and_tool_error(self):
        params = StdioServerParameters(command=sys.executable, args=["-m", "pulseagent_mcp.server"], env=self.env)
        async with Client(params) as client:
            tools = await client.list_tools()
            names = {tool.name for tool in tools.tools}
            self.assertEqual(names, {"get_capabilities", "create_customer_brief", "get_task", "cancel_task"})
            created = await client.call_tool("create_customer_brief", {"request_id": str(uuid4()), "country": "Nigeria"})
            self.assertFalse(created.is_error)
            body = created.structured_content
            self.assertEqual(body["status"], "completed")
            retrieved = await client.call_tool("get_task", {"task_id": body["id"]})
            self.assertEqual(retrieved.structured_content["id"], body["id"])
            failed = await client.call_tool("cancel_task", {"task_id": body["id"]})
            self.assertTrue(failed.is_error)
            self.assertIn("task_not_cancelable", failed.content[0].text)

    async def test_cli_error_keeps_retry_id_without_printing_key(self):
        request_id = str(uuid4())
        args = ["pulseagent", "brief", "--query", "solar", "--request-id", request_id]
        output = io.StringIO()
        with patch.dict(os.environ, {"PULSEAGENT_API_KEY": ""}), patch.object(sys, "argv", args), contextlib.redirect_stderr(output):
            # CLI owns its own event loop, so run it outside this test loop.
            with self.assertRaises(SystemExit) as caught:
                await asyncio.to_thread(main)
        self.assertEqual(caught.exception.code, 1)
        body = json.loads(output.getvalue())
        self.assertEqual(body["request_id"], request_id)
        self.assertNotIn(TEST_KEY, output.getvalue())


if __name__ == "__main__":
    unittest.main()
