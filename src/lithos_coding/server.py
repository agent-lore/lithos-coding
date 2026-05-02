"""FastMCP server exposing the five Lithos-coding tools (FR-1).

This module is a stub. Implementation follows the contracts in
``docs/requirements.md`` FR-1.1 through FR-1.5:

* ``get_implementation_context(feature)`` — wraps ``lithos_retrieve``
* ``get_architecture_decisions(topic)`` — wraps ``lithos_search``
* ``write_adr(title, decision, rationale, alternatives=None)`` — wraps ``lithos_write``
* ``log_finding(summary, knowledge_id=None)`` — wraps ``lithos_finding_post``
* ``report_contradiction(doc_id, description)`` — wraps ``lithos_edge_upsert``

Identity flows via env vars (FR-2): ``LITHOS_URL``, ``LITHOS_TASK_ID``,
``LITHOS_AGENT_ID``, ``LITHOS_PRD_ID``.

Pre-registration of the agent (FR-3) happens here on server startup.
"""

from __future__ import annotations


def run() -> None:
    """Run the FastMCP stdio server. Stub — see docs/requirements.md FR-1."""
    raise NotImplementedError(
        "Implement FastMCP server with the five tools per FR-1.1 to FR-1.5"
    )
